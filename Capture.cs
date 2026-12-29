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
    readonly string folder=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"screenshots");
    ComboBox list=new ComboBox();
    Label status=new Label();
    Button snap=new Button(), refresh=new Button();
    Timer delay=new Timer{Interval=300};
    Target pending;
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
        ClientSize=new Size(400,224);
        Font=new Font("Microsoft JhengHei UI",14,GraphicsUnit.Pixel);
        BackColor=Color.White;
        ForeColor=ink;
        Place(new Label(),"目標視窗",18,16,140,23).Font=new Font(Font,FontStyle.Bold);
        Place(refresh,"重新整理",292,10,90,28).Click+=(s,e)=>RefreshList();
        list.DropDownStyle=ComboBoxStyle.DropDownList;
        list.DropDownWidth=550;
        Place(list,"",18,45,364,30);
        Place(snap,"截取",18,85,132,50).Click+=(s,e)=>BeginCapture();
        snap.BackColor=teal;
        snap.ForeColor=Color.White;
        snap.Font=new Font(Font.FontFamily,19,FontStyle.Bold,GraphicsUnit.Pixel);
        Place(status,"請選擇視窗，並保持畫面可見",18,146,365,25);
        Place(new Button(),"開啟截圖資料夾",18,178,150,32).Click+=(s,e)=>{
            try {Directory.CreateDirectory(folder); Process.Start("explorer.exe","\""+folder+"\"");}
            catch(Exception ex){MessageBox.Show(ex.Message);}
        };
        var pin=Place(new CheckBox{Checked=true},"保持置頂",287,178,100,32);
        pin.CheckedChanged+=(s,e)=>TopMost=pin.Checked;
        SetupLive();
        Shown+=(s,e)=>{
            hasF9=RegisterHotKey(Handle,2,0x4000,0x78);
            UpdateButton();
            if(RegisterHotKey(Handle,1,0x4000,0x77)) snap.Text="截取    F8";
            RefreshList();
        };
        delay.Tick+=(s,e)=>FinishCapture();
    }
    void RefreshList(){
        Target old=list.SelectedItem as Target;
        list.Items.Clear();
        EnumWindows((h,d)=>{
            if(h==Handle || !IsWindowVisible(h)) return true;
            var name=new StringBuilder(512);
            if(GetWindowText(h,name,512)==0 || name.ToString()=="Program Manager") return true;
            uint pid;
            GetWindowThreadProcessId(h,out pid);
            var t=new Target{handle=h,pid=pid,title=name.ToString()};
            list.Items.Add(t);
            if(old!=null && old.handle==h && old.pid==pid) list.SelectedItem=t;
            if(old==null && list.SelectedItem==null){
                try{using(var proc=Process.GetProcessById((int)pid)) if(proc.ProcessName=="scrcpy") list.SelectedItem=t;}
                catch(ArgumentException){}
            }
            return true;
        },IntPtr.Zero);
    }
    protected override void WndProc(ref Message m){
        if(m.Msg==0x312 && m.WParam.ToInt32()==1) BeginCapture();
        if(m.Msg==0x312 && m.WParam.ToInt32()==2) ToggleLive();
        base.WndProc(ref m);
    }
    static bool Valid(Target t){
        uint pid;
        return GetWindowThreadProcessId(t.handle,out pid)!=0 && pid==t.pid && IsWindowVisible(t.handle) && !IsIconic(t.handle);
    }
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
    [STAThread] static void Main(){
        SetProcessDpiAwarenessContext(new IntPtr(-4));
        Application.EnableVisualStyles();
        Application.Run(new Capture());
    }
}

