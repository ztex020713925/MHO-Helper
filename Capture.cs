using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Windows.Forms;
using System.Text;

partial class Capture : Form {
    [DllImport("user32.dll")] static extern bool SetProcessDpiAwarenessContext(IntPtr context);
    [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern IntPtr GetShellWindow();
    [DllImport("user32.dll")] static extern bool IsIconic(IntPtr h);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] static extern bool GetClientRect(IntPtr h, out Rectangle rect);
    [DllImport("user32.dll")] static extern bool ClientToScreen(IntPtr h, ref Point p);
    [DllImport("user32.dll")] static extern bool RegisterHotKey(IntPtr h,int id,uint modifiers,uint key);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h,out uint pid);
    [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h,StringBuilder title,int length);
    delegate bool Visitor(IntPtr h,IntPtr data);
    [DllImport("user32.dll")] static extern bool EnumWindows(Visitor callback,IntPtr data);
    class Target {
        public IntPtr handle;
        public uint pid;
        public string title;
        public override string ToString(){return title+"  ·  "+pid;}
    }
#if DEVELOPER
    readonly Button snap=new Button();
    readonly Button openFolder=new Button();
    bool hasF8;
    readonly string folder=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"screenshots");
    Timer delay=new Timer{Interval=300};
    Target pending;
    bool CapturePending {get{return pending!=null;}}
#else
    bool CapturePending {get{return false;}}
#endif
    readonly ComboBox list=new ComboBox();
    readonly ComboBox language=new ComboBox();
    readonly Label targetLabel=new Label();
    readonly CheckBox pin=new CheckBox{Checked=true};
    readonly Panel legend=new Panel();
    readonly Label status=new Label();
    readonly Button refresh=new Button();
    Color ink=Color.FromArgb(27,43,62);
    Color teal=Color.FromArgb(0,112,102);
    // UI language is independent of the game. Retain the last message across switches.
    string[] message;
    string L(string zh,string en,string ja){
        return language.SelectedIndex==0?zh:language.SelectedIndex==2?ja:en;
    }
    void SetStatus(string zh,string en,string ja,Color color,string detail=""){
        message=new[]{zh+detail,en+detail,ja+detail};
        status.ForeColor=color;
        status.Text=message[language.SelectedIndex];
    }
    void UpdateTitle(){
        string title="MHO Helper  ·  Beta 5";
#if DEVELOPER
        title+=L("  ·  開發版","  ·  Developer","  ·  開発版");
#endif
        if(watching!=null){
            if(markCount<0) title+=L("  ·  等待投影視窗","  ·  Waiting for window","  ·  画面待機中");
            else if(markCount==0) title+=L("  ·  辨識中","  ·  Scanning","  ·  認識中");
            else title+=L("  ·  標記 ","  ·  Marks ","  ·  マーク ")+markCount;
        }
        if(Text!=title) Text=title;
    }
    void ApplyLanguage(){
        UpdateTitle();
        language.AccessibleName=L("介面語言","Display language","表示言語");
        targetLabel.Text=list.AccessibleName=L("遊戲或投影視窗","Game or mirror window","ゲームまたはミラーリング画面");
        refresh.Text=L("重新整理","Refresh","更新");
        pin.Text=L("保持置頂","Always on top","常に手前に表示");
        legend.AccessibleName=L("繪影詞條分級","Visage stat rolls","絵装のステータス評価");
        legend.Invalidate();
#if DEVELOPER
        snap.Text=L("截取","Capture","撮影")+(hasF8?"    F8":"");
        openFolder.Text=L("開啟截圖資料夾","Open screenshots","画像フォルダーを開く");
#endif
        UpdateButton();
        status.Text=message[language.SelectedIndex];
    }
    T Place<T>(T c,string label,int x,int y,int w,int h) where T:Control {
        c.Text=label;
        c.SetBounds(x,y,w,h);
        Controls.Add(c);
        Button b=c as Button;
        if(b!=null){
            b.FlatStyle=FlatStyle.Flat;
            b.FlatAppearance.BorderSize=0;
            b.BackColor=Color.FromArgb(226,235,240);
            b.Cursor=Cursors.Hand;
        }
        return c;
    }
    public Capture(){
        SuspendLayout();
        StartPosition=FormStartPosition.CenterScreen;
        FormBorderStyle=FormBorderStyle.FixedSingle;
        MaximizeBox=false;
        TopMost=true;
        AutoScaleMode=AutoScaleMode.Dpi;
        AutoScaleDimensions=new SizeF(96,96);
#if DEVELOPER
        ClientSize=new Size(464,278);
#else
        ClientSize=new Size(464,242);
#endif
        Font=new Font("Microsoft JhengHei UI",10.5f,GraphicsUnit.Point);
        BackColor=Color.White;
        ForeColor=ink;
        Place(targetLabel,"",18,12,216,30).Font=new Font(Font,FontStyle.Bold);
        targetLabel.TextAlign=ContentAlignment.MiddleLeft;
        Place(refresh,"",240,12,88,30).Click+=(s,e)=>RefreshList();
        language.DropDownStyle=ComboBoxStyle.DropDownList;
        Place(language,"",338,14,108,30);
        language.Items.AddRange(new[]{"繁體中文","English","日本語"});
        string locale=System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName;
        language.SelectedIndex=locale=="zh"?0:locale=="ja"?2:1;
        list.DropDownStyle=ComboBoxStyle.DropDownList;
        list.DropDownWidth=550;
        Place(list,"",18,51,428,30);
#if DEVELOPER
        Place(snap,"",18,90,160,50).Click+=(s,e)=>BeginCapture();
        snap.BackColor=teal;
        snap.ForeColor=Color.White;
        snap.Font=new Font(Font,FontStyle.Bold);
        Place(status,"",18,192,428,38);
        SetStatus("請選擇視窗，並保持畫面可見","Select a window and keep it visible.","ウィンドウを選択し、画面を隠さないでください。",ink);
        Place(openFolder,"",18,232,188,32).Click+=(s,e)=>{
            try {Directory.CreateDirectory(folder); Process.Start("explorer.exe","\""+folder+"\"");}
            catch(Exception ex){MessageBox.Show(ex.Message);}
        };
        Place(pin,"",314,232,132,32);
#else
        Place(status,"",18,192,288,42);
        SetStatus("切到投影畫面，按 F9 辨識目前視窗","Press F9 in the window you want to read.","対象の画面を開き、F9 で読み取ります。",ink);
        Place(pin,"",314,197,132,32);
#endif
        status.TextAlign=ContentAlignment.MiddleLeft;
        status.AutoEllipsis=true;
        status.UseMnemonic=false;
        Place(legend,"",18,152,428,36);
        legend.BackColor=Color.FromArgb(243,246,249);
        legend.Paint+=(s,e)=>Overlay.DrawLegend(e.Graphics,legend,language.SelectedIndex);
        pin.CheckedChanged+=(s,e)=>TopMost=pin.Checked;
        SetupLive();
        language.SelectedIndexChanged+=(s,e)=>ApplyLanguage();
        ApplyLanguage();
        ResumeLayout(true);
        Shown+=(s,e)=>{
            hasF9=RegisterHotKey(Handle,2,0x4000,0x78);
#if DEVELOPER
            hasF8=RegisterHotKey(Handle,1,0x4000,0x77);
#else
            if(!hasF9) SetStatus("F9 無法使用，請選視窗後按開始標記","F9 unavailable. Select a window and click Start overlay.","F9 は使用できません。画面を選んで「表示開始」を押してください。",ink);
#endif
            ApplyLanguage();
            RefreshList();
        };
#if DEVELOPER
        delay.Tick+=(s,e)=>FinishCapture();
#endif
    }
    Target ReadTarget(IntPtr h){
        if(h==IntPtr.Zero || h==Handle || h==GetShellWindow() || !IsWindowVisible(h)) return null;
        var name=new StringBuilder(512);
        if(GetWindowText(h,name,512)==0 || name.ToString()=="Program Manager") return null;
        uint pid;
        if(GetWindowThreadProcessId(h,out pid)==0) return null;
        return new Target{handle=h,pid=pid,title=name.ToString()};
    }
    void RefreshList(){
        Target old=list.SelectedItem as Target;
        list.Items.Clear();
        EnumWindows((h,d)=>{
            var t=ReadTarget(h);
            if(t==null) return true;
            list.Items.Add(t);
            if(old!=null && old.handle==h && old.pid==t.pid) list.SelectedItem=t;
            if(old==null && list.SelectedItem==null){
                try{using(var proc=Process.GetProcessById((int)t.pid)) if(proc.ProcessName=="scrcpy") list.SelectedItem=t;}
                catch(ArgumentException){}
            }
            return true;
        },IntPtr.Zero);
    }
#if !DEVELOPER
    void PlayerHotKey(IntPtr foreground){
        // F9 always stops an active session. In the helper, respect the manual selection.
        if(watching!=null || foreground==Handle){ToggleLive();return;}
        var target=ReadTarget(foreground);
        if(target==null){
            SetStatus("請切到投影視窗再按 F9","Switch to the mirror window and press F9.","ミラーリング画面で F9 を押してください。",ink);
            return;
        }
        // Keep the manual list in sync even if the projection opened after the helper.
        foreach(Target item in list.Items){
            if(item.handle==target.handle && item.pid==target.pid){
                list.SelectedItem=item;
                ToggleLive();
                return;
            }
        }
        list.SelectedIndex=list.Items.Add(target);
        ToggleLive();
    }
#endif
    protected override void WndProc(ref Message m){
#if DEVELOPER
        if(m.Msg==0x312 && m.WParam.ToInt32()==1) BeginCapture();
        if(m.Msg==0x312 && m.WParam.ToInt32()==2) ToggleLive();
#else
        if(m.Msg==0x312 && m.WParam.ToInt32()==2) PlayerHotKey(GetForegroundWindow());
#endif
        base.WndProc(ref m);
    }
    static bool Valid(Target t){
        uint pid;
        return GetWindowThreadProcessId(t.handle,out pid)!=0 && pid==t.pid && IsWindowVisible(t.handle) && !IsIconic(t.handle);
    }
#if DEVELOPER
    void BeginCapture(){
        if(pending!=null) return;
        var t=list.SelectedItem as Target;
        if(t==null){SetStatus("請先從清單選擇遊戲視窗","Select the game window first.","先にゲーム画面を選択してください。",ink);return;}
        if(!Valid(t)){SetStatus("請還原目標視窗，或重新整理清單","Restore the window or refresh the list.","画面を再表示するか、一覧を更新してください。",ink);return;}
        pending=t;
        overlay.Hide();
        SetForegroundWindow(t.handle);
        if(WindowState!=FormWindowState.Minimized) Hide();
        delay.Start();
    }
    void FinishCapture(){
        delay.Stop();
        try {
            var h=pending.handle;
            Rectangle r;
            Point p=Point.Empty;
            if(!Valid(pending) || GetForegroundWindow()!=h || !GetClientRect(h,out r) ||
                !ClientToScreen(h,ref p) || r.Width<=0 || r.Height<=0)
            {
                SetStatus("請切到目標視窗後再試一次","Switch to the selected window and try again.","対象の画面を開いてから再度お試しください。",Color.Firebrick);
                return;
            }
            if(!Screen.FromHandle(h).Bounds.Contains(new Rectangle(p,r.Size))){
                SetStatus("請將目標視窗完整移到同一個螢幕","Move the entire window onto one monitor.","ウィンドウ全体を 1 台のモニターに収めてください。",Color.Firebrick);
                return;
            }
            string file=DateTime.Now.ToString("yyyyMMdd_HHmmss_fff")+".png";
            using(var bmp=new Bitmap(r.Width,r.Height,PixelFormat.Format24bppRgb)){
                using(var g=Graphics.FromImage(bmp)) g.CopyFromScreen(p,Point.Empty,r.Size);
                if(GetForegroundWindow()!=h){
                    SetStatus("視窗已切換，請重新截取","Window changed. Try again.","画面が切り替わりました。もう一度撮影してください。",Color.Firebrick);
                    return;
                }
                Directory.CreateDirectory(folder);
                bmp.Save(Path.Combine(folder,file),ImageFormat.Png);
            }
            SetStatus("已儲存","Saved","保存完了",teal,"  "+file+"   "+r.Width+" × "+r.Height);
        } catch(Exception ex){SetStatus("截取失敗","Capture failed","撮影失敗",Color.Firebrick,"  "+ex.Message);}
        finally {pending=null; ShowWindowWithoutFocus();}
    }
    protected override bool ShowWithoutActivation {get{return pending==null && IsHandleCreated;}}
    void ShowWindowWithoutFocus(){if(!Visible) Show();}
#endif
    [STAThread] static void Main(){
        SetProcessDpiAwarenessContext(new IntPtr(-4));
        Application.EnableVisualStyles();
        Application.Run(new Capture());
    }
}

