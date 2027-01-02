package tr.atanaliz.mobil;

import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.*;
import android.view.WindowInsets;
import android.view.View;
import java.io.IOException;
import java.io.ByteArrayInputStream;
import android.widget.FrameLayout;
import android.os.Build;
import android.widget.Toast;

public final class MainActivity extends Activity {
    private WebView view;
    private boolean paused;
    @Override protected void onPause(){
        paused=true;
        super.onPause();
    }
    @Override protected void onResume(){
        super.onResume();
        if(paused && view!=null)view.evaluateJavascript("if(typeof resumeUpdates==='function')resumeUpdates()",null);
        paused=false;
    }
    private static final String HOST = "appassets.androidplatform.net";
    private static final String REPO = "murattksz-hue/at-yarisi/";

    private static WebResourceResponse denied() {
        return new WebResourceResponse("text/plain", "UTF-8", null);
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        view = new WebView(this);
        view.setBackgroundColor(0xFF081422);
        FrameLayout root=new FrameLayout(this);
        root.setBackgroundColor(0xFF081422);
        root.addView(view);
        root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
          @Override public WindowInsets onApplyWindowInsets(View v, WindowInsets i) {
            v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),
                         i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());
            return i.consumeSystemWindowInsets();
          }
        });
        setContentView(root);
        WebSettings settings = view.getSettings();
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setDomStorageEnabled(true);
        settings.setJavaScriptEnabled(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        view.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req) {
                if(req.isForMainFrame() && req.hasGesture() &&
                   "atanaliz://riders".equals(req.getUrl().toString())) {
                    if(Build.VERSION.SDK_INT>=33 && checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=0){
                        requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},415);
                    } else setAlerts(!RiderJob.enabled(MainActivity.this));
                }
                return true;
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest req) {
                Uri u = req.getUrl();
                if (!"https".equals(u.getScheme()) || !"GET".equals(req.getMethod())) return denied();
                String path = u.getPath();
                if(path == null) return denied();
                if ("raw.githubusercontent.com".equals(u.getHost()) && path.startsWith("/"+REPO)) return null;
                if ("api.github.com".equals(u.getHost()) && path.startsWith("/repos/"+REPO+"contents/")) return null;
                if(HOST.equals(u.getHost()) && path.equals("/alerts.json")){
                    return response("{\"enabled\":"+RiderJob.enabled(MainActivity.this)+"}");
                }
                if(HOST.equals(u.getHost()) && path.matches("/(program|results|official)/[0-9]{8}/[A-Z]+[.]json")){
                    String[] parts=path.split("/");
                    try{
                        if(parts[1].equals("official"))return response(RiderJob.official(parts[2],parts[3].replace(".json","")));
                        if(parts[1].equals("results"))return response(RiderJob.results(parts[2],parts[3].replace(".json","")));
                        return response(RiderJob.program(MainActivity.this,parts[2],parts[3].replace(".json","")).toString());}
                    catch(Exception e){return denied();}
                }
                if (!HOST.equals(u.getHost()) || !path.matches("/[A-Za-z0-9_-]+[.][a-z]+")) return denied();
                String mime;
                switch(path.substring(path.lastIndexOf('.')+1)) {
                    case "html": mime="text/html"; break;
                    case "js": mime="application/javascript"; break;
                    case "css": mime="text/css"; break;
                    case "json": mime="application/json"; break;
                    case "svg": mime="image/svg+xml"; break;
                    case "png": mime="image/png"; break;
                    case "webmanifest": mime="application/manifest+json"; break;
                    default: return denied();
                }
                try {
                    return new WebResourceResponse(mime, "UTF-8",getAssets().open(path.substring(1)));
                } catch(IOException ex) { return denied(); }
            }
        });
        view.loadUrl("https://"+HOST+"/index.html");
    }

    private static WebResourceResponse response(String text){
        WebResourceResponse out=new WebResourceResponse("application/json","UTF-8",
            new ByteArrayInputStream(text.getBytes(java.nio.charset.StandardCharsets.UTF_8)));
        out.setResponseHeaders(java.util.Collections.singletonMap("Cache-Control","no-store"));
        return out;
    }
    private void setAlerts(boolean requested){
        boolean on=RiderJob.toggle(this,requested);
        Toast.makeText(this,on?"Jokey bildirimleri açıldı":requested?"Bildirim iznini ayarlardan kontrol edin":"Bildirimler kapalı",Toast.LENGTH_LONG).show();
        view.evaluateJavascript("readAlerts()",null);
    }
    @Override public void onRequestPermissionsResult(int code,String[] names,int[] grants){
        super.onRequestPermissionsResult(code,names,grants);
        if(code==415)setAlerts(true);
    }
    @Override public void onBackPressed() {
        view.evaluateJavascript("typeof back==='function' && back()", new ValueCallback<String>() {
          @Override public void onReceiveValue(String value) {
            if (!"true".equals(value)) finish();
          }
        });
    }
    @Override protected void onDestroy() {
        view.destroy();
        super.onDestroy();
    }
}
