using System;
using System.Drawing;
using System.Windows.Forms;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Collections.Generic;

// Pixel coordinates are relative to the selected window's client area.
sealed class Overlay : Form {
    [DllImport("user32.dll")] static extern bool SetWindowDisplayAffinity(IntPtr hwnd,uint affinity);
    // Low, medium, high, top, fixed. Uncertain reads stay unmarked.
    static readonly Color[] colors={Color.FromArgb(255,72,66),Color.FromArgb(255,139,20),
        Color.FromArgb(36,242,123),Color.FromArgb(255,215,0),Color.FromArgb(99,173,255)};
    static readonly Color outline=Color.FromArgb(90,235,250);
    static readonly Color darkEdge=Color.FromArgb(11,23,30);
    static readonly string[][] legendLabels={
        new[]{"頂檔","高檔","中檔","低檔","固定值"},
        new[]{"Highest","High","Medium","Low","Fixed"},
        new[]{"最高値","高め","中程度","低め","固定値"}
    };
    internal static void DrawLegend(Graphics g,Control panel,int language){
        int[] grades={3,2,1,0,4};
        string[] labels=legendLabels[language];
        int cell=panel.Width/5, d=panel.Height*2/5;
        var previous=g.SmoothingMode;
        g.SmoothingMode=System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
        for(int i=0;i<grades.Length;i++){
            int x=i*cell+cell/9, y=(panel.Height-d)/2;
            using(var brush=new SolidBrush(colors[grades[i]])){
                g.FillEllipse(brush,x,y,d,d);
                g.DrawEllipse(Pens.SlateGray,x,y,d,d);
            }
            var label=new Rectangle(x+d+cell/14,0,cell-d-cell/7,panel.Height);
            TextRenderer.DrawText(g,labels[i],panel.Font,label,panel.ForeColor,
                TextFormatFlags.NoPadding|TextFormatFlags.VerticalCenter|TextFormatFlags.SingleLine);
        }
        g.SmoothingMode=previous;
    }
    static void Frame(Graphics g, Rectangle bounds, Color color, int thickness){
        using(var edge=new Pen(darkEdge,thickness+2))
        using(var line=new Pen(color,thickness)){
            g.DrawRectangle(edge,bounds);
            g.DrawRectangle(line,bounds);
        }
    }
    static readonly HashSet<string> setNames=new HashSet<string>{
        "猛力","灼焰","水御","湧雷","武技","引導","恩賜","守護","破龍","共鳴","冰霜","風暴之主宰","不屈毀滅者"
    };
    readonly Dictionary<string,Bitmap> icons=new Dictionary<string,Bitmap>();
    protected override void Dispose(bool disposing){
        if(disposing){
            foreach(var icon in icons.Values) if(icon!=null) icon.Dispose();
            icons.Clear();
        }
        base.Dispose(disposing);
    }
    Bitmap LoadIcon(string name){
        Bitmap icon;
        if(icons.TryGetValue(name,out icon)) return icon;
        string path=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"sets",name+".png");
        if(File.Exists(path)){
            try {
                using(var source=Image.FromFile(path)) icon=new Bitmap(source);
            } catch(IOException){} catch(UnauthorizedAccessException){}
              catch(ArgumentException){} catch(OutOfMemoryException){}
        }
        if(icon==null){
            using(var stream=typeof(Overlay).Assembly.GetManifestResourceStream("sets."+name+".png")){
                if(stream!=null) using(var source=Image.FromStream(stream)) icon=new Bitmap(source);
            }
        }
        icons[name]=icon;
        return icon;
    }
    void DrawSets(Graphics g,Rectangle tile,string field,string placement){
        var keys=Array.FindAll(field.Split('+'),k=>setNames.Contains(k) && LoadIcon(k)!=null);
        if(keys.Length==0) return;
        bool friend=placement=="left" || placement=="right";
        var bounds=tile;
        // Include the star and notification dot without drawing across them.
        if(friend) bounds.Inflate((int)Math.Round(tile.Width*.10),(int)Math.Round(tile.Height*.15));
        Frame(g,bounds,outline,tile.Width>=64?2:1);
        int side=Math.Min((Width-2)/keys.Length-2,Math.Max(14,(int)Math.Round(tile.Width*(friend?0.37:0.30))));
        if(side<1 || Height<side+4) return;
        int width=(side+2)*keys.Length+2;
        int left=Math.Max(0,Math.Min(Width-width,tile.X+(tile.Width-width)/2));
        int top=Math.Max(0,Math.Min(Height-side-4,tile.Y-(int)Math.Round(side*0.72)-2));
        if(friend){
            int gap=Math.Max(4,tile.Width/10);
            left=placement=="left"?bounds.Left-gap-width:bounds.Right+gap;
            top=tile.Y+(tile.Height-side-4)/2;
        }
        left=Math.Max(2,Math.Min(Width-width-2,left));
        top=Math.Max(2,Math.Min(Height-side-6,top));
        using(var dark=new SolidBrush(darkEdge))
            g.FillRectangle(dark,left,top,width,side+4);
        Frame(g,new Rectangle(left,top,width,side+4),outline,1);
        for(int i=0;i<keys.Length;i++){
            var slot=new Rectangle(left+2+i*(side+2),top+2,side,side);
            g.DrawImage(LoadIcon(keys[i]),slot);
        }
    }
    static void DrawCost(Graphics g,Rectangle tile,int cost){
        if(cost!=1 && cost!=3 && cost!=4) return;
        int px=Math.Max(10,Math.Min(22,(int)Math.Round(tile.Width*.16)));
        string label=(tile.Width<62?"C":"Cost ")+cost;
        const TextFormatFlags flags=TextFormatFlags.HorizontalCenter|TextFormatFlags.VerticalCenter|
            TextFormatFlags.NoPadding|TextFormatFlags.SingleLine|TextFormatFlags.PreserveGraphicsTranslateTransform;
        using(var font=new Font("Segoe UI",px,FontStyle.Bold,GraphicsUnit.Pixel))
        using(var bg=new SolidBrush(darkEdge)){
            var text=TextRenderer.MeasureText(g,label,font,Size.Empty,flags);
            int w=text.Width+8, h=Math.Max(px+5,text.Height+2);
            var box=new Rectangle(tile.Right-w+3,tile.Bottom-h+Math.Min(2,tile.Width/3-15),w,h);
            g.FillRectangle(bg,box);
            Frame(g,box,outline,1);
            TextRenderer.DrawText(g,label,font,box,Color.White,flags);
        }
    }
    static void DrawGradeDot(Graphics g,Rectangle frame,Color color){
        int d=Math.Max(6,Math.Min(22,(int)Math.Round(frame.Height*.66)));
        var circle=new Rectangle(frame.Right+Math.Max(4,frame.Height/4),frame.Y+(frame.Height-d)/2,d,d);
        using(var fill=new SolidBrush(color))
        using(var rim=new Pen(darkEdge,d>=12?2:1)){
            g.FillEllipse(fill,circle);
            g.DrawEllipse(rim,circle);
        }
    }
    string marks="";
    public Overlay(){
        FormBorderStyle=FormBorderStyle.None;
        StartPosition=FormStartPosition.Manual;
        ShowInTaskbar=false;
        TopMost=true;
        BackColor=TransparencyKey=Color.Magenta;
        DoubleBuffered=true;
        AutoScaleMode=AutoScaleMode.None;
    }
    protected override CreateParams CreateParams {
        get {
            var p=base.CreateParams;
            p.ExStyle|=0x80000 | 0x20 | 0x08000000 | 0x80; // layered, click-through, no activate, tool window
            return p;
        }
    }
    protected override bool ShowWithoutActivation {get{return true;}}
    protected override void OnHandleCreated(EventArgs e){
        base.OnHandleCreated(e);
        // Exclude from modern Windows capture. ImageGrab also omits layered windows by default.
        SetWindowDisplayAffinity(Handle,0x11);
    }
    public void Display(Rectangle bounds,string result){
        if(String.IsNullOrWhiteSpace(result)){Hide();return;}
        if(Bounds!=bounds) Bounds=bounds;
        if(marks!=result){marks=result; Invalidate();}
        if(!Visible) Show();
    }
    protected override void OnPaint(PaintEventArgs e){
        var g=e.Graphics;
        foreach(var item in marks.Split(';')){
            var fields=item.Split(',');
            int x,y,w,h,grade;
            if((fields.Length<5 || fields.Length>7) || !Int32.TryParse(fields[0],out x) || !Int32.TryParse(fields[1],out y) ||
               !Int32.TryParse(fields[2],out w) || !Int32.TryParse(fields[3],out h) ||

               w<1 || h<1 || w>Width || h>Height) continue;
            if(!Int32.TryParse(fields[4],out grade)){
                var tile=new Rectangle(x,y,w,h);
                DrawSets(g,tile,fields[4],fields.Length>=6?fields[5]:"top");
                int cost;
                if(fields.Length==7 && fields[5]=="top" && Int32.TryParse(fields[6],out cost))
                    DrawCost(g,tile,cost);
                continue;
            }
            if(grade<0 || grade>=colors.Length) continue;
            var frame=new Rectangle(x,y,w,h);
            Frame(g,frame,colors[grade],h>=18?3:2);
            DrawGradeDot(g,frame,colors[grade]);
        }
    }
}

partial class Capture {
    readonly Overlay overlay=new Overlay();
    readonly Timer tracker=new Timer{Interval=45};
    readonly Button live=new Button();
    readonly Stopwatch clock=Stopwatch.StartNew();
    Process analyzer;
    Target watching;
    bool busy,hasF9;
    int markCount=-1;
    void SetMarkCount(int value){
        if(markCount==value) return;
        markCount=value;
        UpdateTitle();
    }
    const int MaxFrameAgeMs=850;
    Rectangle requested;
    long sent,nextScan;
    void SetupLive(){
#if DEVELOPER
        Place(live,"",188,90,258,50);
#else
        Place(live,"",18,90,428,50);
#endif
        live.Click+=(s,e)=>ToggleLive();
        live.Font=new Font(Font,FontStyle.Bold);
        tracker.Tick+=(s,e)=>Track();
        FormClosed+=(s,e)=>{StopLive();overlay.Dispose();tracker.Dispose();};
    }
    void UpdateButton(){
        live.Text=(watching==null?L("開始標記","Start overlay","表示開始"):L("停止標記","Stop overlay","表示停止"))+(hasF9?"    F9":"");
        live.BackColor=watching==null?ink:Color.Firebrick;
        live.ForeColor=Color.White;
    }
    void StopLive(){
        tracker.Stop();
        overlay.Hide();
        watching=null;
        markCount=-1;
        UpdateTitle();
        busy=false;
        if(analyzer!=null){
            var old=analyzer;
            analyzer=null;
            try {if(!old.HasExited) old.Kill();} catch(InvalidOperationException){} catch(System.ComponentModel.Win32Exception){}
            old.Dispose();
        }
        list.Enabled=refresh.Enabled=true;
        UpdateButton();
    }
    void EndSession(string zh,string en,string ja,bool error=true,string detail=""){
        StopLive();
        SetStatus(zh,en,ja,error?Color.Firebrick:ink,detail);
        WindowState=FormWindowState.Normal;
        Show();
    }
    void ToggleLive(){
        if(CapturePending) return;
        if(watching!=null){EndSession("已停止即時標記","Overlay stopped.","表示を停止しました。",false);return;}
        var t=list.SelectedItem as Target;
        if(t==null || !Valid(t)){
            SetStatus("請先開啟投影，並選擇可見的視窗","Select a visible game or mirror window.","ゲーム画面を表示して選択してください。",ink);
            return;
        }
        try {
            string dir=AppDomain.CurrentDomain.BaseDirectory;
            string reader=Path.Combine(dir,"runtime","MHO_Reader.exe");
            bool portable=File.Exists(reader);
            if(!portable && !File.Exists(Path.Combine(dir,"analyze.py"))){
                EndSession("缺少辨識程式，請完整解壓縮","Reader missing. Extract the entire ZIP.","認識プログラムがありません。ZIP をすべて展開してください。");
                return;
            }
            foreach(string file in new[]{"glyphs.npz","daily.npz","panel_headers.npz","map_header.npz","map_icons.npz"}){
                if(!portable && file=="map_icons.npz") continue;
                if(!File.Exists(Path.Combine(portable?Path.Combine(dir,"runtime","_internal"):dir,file))){
                    EndSession("缺少辨識資料","Missing data file","認識データがありません",true,"  "+file);
                    return;
                }
            }
            var start=new ProcessStartInfo(portable?reader:"python.exe",portable?"":"-u analyze.py"){
                WorkingDirectory=dir,UseShellExecute=false,CreateNoWindow=true,
                RedirectStandardInput=true,RedirectStandardOutput=true,
                StandardOutputEncoding=System.Text.Encoding.UTF8
            };
            start.EnvironmentVariables["PYTHONIOENCODING"]="utf-8";
            var worker=Process.Start(start);
            analyzer=worker;
            worker.OutputDataReceived+=(sender,args)=>{
                try { BeginInvoke((Action)(()=>{if(worker==analyzer) Receive(args.Data);})); }
                catch(InvalidOperationException){} // Closing the form
            };
            worker.BeginOutputReadLine();
            watching=t;
            UpdateTitle();
            nextScan=0;
            list.Enabled=refresh.Enabled=false;
            UpdateButton();
            if(hasF9)
                SetStatus("切回遊戲即可顯示，再按 F9 停止","Return to the game. Press F9 to stop.","ゲーム画面に戻り、F9 で停止します。",teal);
            else
                SetStatus("切回遊戲即可顯示。要停止時請還原工具。","Return to the game. Reopen this window to stop.","ゲーム画面に戻ります。停止するにはツールを再表示してください。",teal);
            SetForegroundWindow(t.handle);
            WindowState=FormWindowState.Minimized;
            tracker.Start();
        } catch(Exception ex){EndSession("啟動失敗","Could not start","起動できません",true,"  "+ex.Message);}
    }
    bool CurrentBounds(out Rectangle bounds){
        bounds=Rectangle.Empty;
        Rectangle r;
        Point p=Point.Empty;
        if(watching==null || CapturePending || !Valid(watching) || GetForegroundWindow()!=watching.handle ||
           !GetClientRect(watching.handle,out r) || !ClientToScreen(watching.handle,ref p) ||
           r.Width<1 || r.Height<1) return false;
        bounds=new Rectangle(p,r.Size);
        return true;
    }
    void Track(){
        if(watching==null) return;
        uint pid;
        if(GetWindowThreadProcessId(watching.handle,out pid)==0 || pid!=watching.pid){
            EndSession("目標視窗已關閉，請重新整理","Window closed. Refresh the list.","画面が閉じられました。一覧を更新してください。",false);return;
        }
        long now=clock.ElapsedMilliseconds;
        if(busy && now-sent>12000){EndSession("辨識逾時，請重新啟動標記","Reader timed out. Restart the overlay.","時間切れです。表示を再開してください。");return;}
        Rectangle bounds;
        if(!CurrentBounds(out bounds)){overlay.Hide();SetMarkCount(-1);requested=Rectangle.Empty;return;}
        if(overlay.Visible){
            if(overlay.Size!=bounds.Size || (busy && now-sent>MaxFrameAgeMs)) overlay.Hide();
            else if(overlay.Location!=bounds.Location) overlay.Location=bounds.Location;
        }
        if(busy || now<nextScan) return;
        busy=true;
        sent=now;
        nextScan=now+240;
        requested=bounds;
        try {analyzer.StandardInput.WriteLine("{0} {1} {2}",watching.handle.ToInt64(),bounds.Width,bounds.Height);}
        catch(Exception){EndSession("無法連線至辨識程式","Cannot reach the reader.","認識プログラムに接続できません。");}
    }
    void Receive(string line){
        busy=false;
        if(line==null){EndSession("辨識程式已結束，請檢查檔案是否完整","Reader stopped. Check for missing files.","認識が終了しました。ファイルを確認してください。");return;}
        Rectangle current;
        if(clock.ElapsedMilliseconds-sent<=MaxFrameAgeMs && CurrentBounds(out current) && current==requested){
            overlay.Display(current,line);
            SetMarkCount(String.IsNullOrWhiteSpace(line)?0:line.Split(';').Length);
        } else {
            overlay.Hide();
            SetMarkCount(-1);
        }
    }
}






