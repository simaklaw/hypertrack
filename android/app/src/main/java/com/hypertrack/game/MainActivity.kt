package com.hypertrack.game

import android.annotation.SuppressLint
import android.os.Bundle
import android.view.View
import android.view.WindowManager
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.webkit.WebViewAssetLoader

/**
 * Обёртка над HTML-игрой: страница и vendor/three.r128.min.js лежат в assets (копируются скриптом sync.sh), игра работает без интернета.
 * Любой запрос к CDN с three.js подменяется локальным файлом.
 */
class MainActivity : AppCompatActivity() {

    private lateinit var web: WebView
    private var lastBack = 0L

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        WindowCompat.setDecorFitsSystemWindows(window, false)

        val loader = WebViewAssetLoader.Builder()
            .addPathHandler("/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        web = WebView(this).apply {
            setBackgroundColor(0xFF000000.toInt())
            overScrollMode = View.OVER_SCROLL_NEVER
            isVerticalScrollBarEnabled = false
            settings.apply {
                javaScriptEnabled = true
                domStorageEnabled = true                       // рекорды и прокачка в localStorage
                mediaPlaybackRequiresUserGesture = false       // WebAudio без лишних блокировок
                cacheMode = WebSettings.LOAD_DEFAULT
                allowFileAccess = false
                setSupportZoom(false)
                builtInZoomControls = false
            }
            webViewClient = object : WebViewClient() {
                override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
                    val url = request.url
                    if (url.host == "appassets.androidplatform.net") return loader.shouldInterceptRequest(url)
                    val s = url.toString()
                    if (s.contains("three") && s.endsWith(".js")) {
                        return WebResourceResponse("application/javascript", "utf-8", assets.open("vendor/three.r128.min.js"))
                    }
                    return null
                }
            }
            loadUrl("https://appassets.androidplatform.net/index.html")
        }
        setContentView(web)
        hideSystemBars()

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                val now = System.currentTimeMillis()
                if (now - lastBack < 2000) { finish(); return }
                lastBack = now
                // Esc ставит игру на паузу; второе нажатие подряд выходит из приложения
                web.evaluateJavascript(
                    "window.dispatchEvent(new KeyboardEvent('keydown',{code:'Escape'}))", null
                )
                Toast.makeText(this@MainActivity, "Нажми ещё раз, чтобы выйти", Toast.LENGTH_SHORT).show()
            }
        })
    }

    private fun hideSystemBars() {
        val c = WindowInsetsControllerCompat(window, window.decorView)
        c.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        c.hide(WindowInsetsCompat.Type.systemBars())
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) hideSystemBars()
    }

    override fun onPause() { web.onPause(); web.pauseTimers(); super.onPause() }
    override fun onResume() { super.onResume(); web.resumeTimers(); web.onResume() }
    override fun onDestroy() { web.destroy(); super.onDestroy() }
}
