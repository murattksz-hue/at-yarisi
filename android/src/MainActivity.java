package tr.atanaliz.mobil;

import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.*;
import android.view.WindowInsets;
import android.view.View;
import java.io.IOException;

public final class MainActivity extends Activity {
    private WebView view;
    private static final String HOST = "appassets.androidplatform.net";
    private static final String REPO = "murattksz-hue/at-yarisi/";

    private static WebResourceResponse denied() {
        return new WebResourceResponse("text/plain", "UTF-8", null);
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        view = new WebView(this);
        view.setBackgroundColor(0xFF081422);
        view.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
          @Override public WindowInsets onApplyWindowInsets(View v, WindowInsets i) {
            v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),
                         i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());
            return i;
          }
        });
        setContentView(view);
        WebSettings settings = view.getSettings();
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setDomStorageEnabled(true);
        settings.setJavaScriptEnabled(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        view.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req) {
                return true;
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest req) {
                Uri u = req.getUrl();
                if (!"https".equals(u.getScheme()) || !"GET".equals(req.getMethod())) return denied();
                String path = u.getPath();
                if(path == null) return denied();
                if ("raw.githubusercontent.com".equals(u.getHost()) && path.startsWith("/"+REPO)) return null;
                if ("api.github.com".equals(u.getHost()) && path.startsWith("/repos/"+REPO+"contents/")) return null;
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
