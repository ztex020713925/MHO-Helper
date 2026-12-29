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
    readonly string folder=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"screenshots");
    Timer delay=new Timer{Interval=300};
    Target pending;
    bool CapturePending {get{return pending!=null;}}
#else
    bool CapturePending {get{return false;}}
#endif
    readonly ComboBox list=new ComboBox();
    readonly Label status=new Label();
    readonly Button refresh=new Button();
    Color ink=Color.FromArgb(27,43,62);
    Color teal=Color.FromArgb(0,112,102);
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
        Text="MHO Helper  |  繪影判讀與套裝圖示";
        StartPosition=FormStartPosition.CenterScreen;
        FormBorderStyle=FormBorderStyle.FixedSingle;
        MaximizeBox=false;
        TopMost=true;
        AutoScaleMode=AutoScaleMode.Dpi;
        AutoScaleDimensions=new SizeF(96,96);
#if DEVELOPER
        Text+="  ·  開發版";
        ClientSize=new Size(400,262);
#else
        ClientSize=new Size(400,228);
#endif
        Font=new Font("Microsoft JhengHei UI",14,GraphicsUnit.Pixel);
        BackColor=Color.White;
        ForeColor=ink;
        Place(new Label(),"遊戲或投影視窗",18,16,260,23).Font=new Font(Font,FontStyle.Bold);
        Place(refresh,"重新整理",292,10,90,28).Click+=(s,e)=>RefreshList();
        list.DropDownStyle=ComboBoxStyle.DropDownList;
        list.DropDownWidth=550;
        Place(list,"",18,45,364,30);
#if DEVELOPER
        Place(snap,"截取",18,85,132,50).Click+=(s,e)=>BeginCapture();
        snap.BackColor=teal;
        snap.ForeColor=Color.White;
        snap.Font=new Font(Font.FontFamily,19,FontStyle.Bold,GraphicsUnit.Pixel);
        Place(status,"請選擇視窗，並保持畫面可見",18,188,365,25);
        Place(new Button(),"開啟截圖資料夾",18,218,150,32).Click+=(s,e)=>{
            try {Directory.CreateDirectory(folder); Process.Start("explorer.exe","\""+folder+"\"");}
            catch(Exception ex){MessageBox.Show(ex.Message);}
        };
        var pin=Place(new CheckBox{Checked=true},"保持置頂",287,218,100,32);
#else
        Place(status,"切到投影畫面，按 F9 辨識目前視窗",18,191,264,26).TextAlign=ContentAlignment.MiddleLeft;
        var pin=Place(new CheckBox{Checked=true},"保持置頂",290,188,96,32);
#endif
        var legend=Place(new Panel(),"",18,146,364,34);
        legend.BackColor=Color.FromArgb(243,246,249);
        legend.AccessibleName="繪影詞條分級";
        legend.Paint+=(s,e)=>Overlay.DrawLegend(e.Graphics,legend);
        pin.CheckedChanged+=(s,e)=>TopMost=pin.Checked;
        SetupLive();
        Shown+=(s,e)=>{
            hasF9=RegisterHotKey(Handle,2,0x4000,0x78);
            UpdateButton();
#if DEVELOPER
            if(RegisterHotKey(Handle,1,0x4000,0x77)) snap.Text="截取    F8";
#else
            if(!hasF9) status.Text="F9 無法使用，請選視窗後按開始標記";
#endif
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
            status.Text="請切到投影視窗再按 F9";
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
        if(t==null){status.Text="請先從清單選擇遊戲視窗";return;}
        if(!Valid(t)){status.Text="請還原目標視窗，或重新整理清單";return;}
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
                throw new Exception("請切到目標視窗後再試一次");
            if(!Screen.FromHandle(h).Bounds.Contains(new Rectangle(p,r.Size)))
                throw new Exception("請將目標視窗完整移到同一個螢幕");
            string file=DateTime.Now.ToString("yyyyMMdd_HHmmss_fff")+".png";
            using(var bmp=new Bitmap(r.Width,r.Height,PixelFormat.Format24bppRgb)){
                using(var g=Graphics.FromImage(bmp)) g.CopyFromScreen(p,Point.Empty,r.Size);
                if(GetForegroundWindow()!=h) throw new Exception("視窗已切換，請重新截取");
                Directory.CreateDirectory(folder);
                bmp.Save(Path.Combine(folder,file),ImageFormat.Png);
            }
            status.ForeColor=teal;
            status.Text="已儲存  "+file+"   "+r.Width+" × "+r.Height;
        } catch(Exception ex){status.ForeColor=Color.Firebrick;status.Text=ex.Message;}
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

