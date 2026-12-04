(function(){
"use strict";
var KEY="fenicsx-site-done";
function loadDone(){try{return JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){return {}}}
function saveDone(d){try{localStorage.setItem(KEY,JSON.stringify(d))}catch(e){}}
function root(){return document.documentElement}

/* theme toggle */
function applyTheme(t){if(t==="light"||t==="dark")root().setAttribute("data-theme",t);else root().removeAttribute("data-theme")}
try{applyTheme(localStorage.getItem("fenicsx-site-theme"))}catch(e){}
function setupTheme(){
  var b=document.querySelector(".theme-toggle");if(!b)return;
  b.addEventListener("click",function(){
    var cur=root().getAttribute("data-theme");
    if(!cur)cur=matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";
    var next=cur==="dark"?"light":"dark";
    applyTheme(next);try{localStorage.setItem("fenicsx-site-theme",next)}catch(e){}
  });
}

/* copy buttons: a Copy button on shell commands, and a small one on every Python code box */
function copyText(text,btn){
  function ok(){var o=btn.textContent;btn.textContent="Copied";setTimeout(function(){btn.textContent=o},1400)}
  function fallback(){var t=document.createElement("textarea");t.value=text;t.style.position="fixed";t.style.opacity="0";document.body.appendChild(t);t.select();try{document.execCommand("copy");ok()}catch(e){}document.body.removeChild(t)}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(text).then(ok,fallback)}else fallback();
}
function setupCode(){
  document.querySelectorAll("pre.cmd").forEach(function(pre){
    var wrap=document.createElement("div");wrap.className="pre-wrap";
    pre.parentNode.insertBefore(wrap,pre);
    wrap.appendChild(pre);
    var box=document.createElement("div");box.className="btns";
    var b=document.createElement("button");b.type="button";b.className="copy";b.textContent="Copy";
    b.addEventListener("click",function(){copyText(pre.innerText.replace(/\n$/,""),b)});
    box.appendChild(b);wrap.appendChild(box);
  });
}

function setupCodeCopy(){
  document.querySelectorAll("pre.frag, .walk .step > pre").forEach(function(pre){
    var code=pre.querySelector("code")||pre;
    var b=document.createElement("button");b.type="button";b.className="codecopy";b.textContent="Copy";
    b.setAttribute("aria-label","Copy this code");
    b.addEventListener("click",function(e){e.stopPropagation();copyText(code.innerText.replace(/\n$/,""),b)});
    b.addEventListener("keydown",function(e){e.stopPropagation()});
    pre.appendChild(b);
  });
}

/* walkthrough steps */
function setupWalk(){
  document.querySelectorAll(".walk .step").forEach(function(s){
    s.setAttribute("tabindex","0");
    function toggle(){var on=s.classList.contains("active");
      s.parentNode.querySelectorAll(".step.active").forEach(function(x){x.classList.remove("active")});
      if(!on)s.classList.add("active")}
    s.addEventListener("click",function(e){if(window.getSelection&&String(window.getSelection()))return;toggle()});
    s.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();toggle()}});
  });
}

/* done checkbox and landing ticks */
function setupDone(){
  var d=loadDone();
  var cb=document.querySelector("input[data-done]");
  if(cb){var id=cb.getAttribute("data-done");cb.checked=!!d[id];
    cb.addEventListener("change",function(){var x=loadDone();if(cb.checked)x[id]=1;else delete x[id];saveDone(x)})}
  document.querySelectorAll(".card[data-chapter]").forEach(function(c){
    if(d[c.getAttribute("data-chapter")])c.classList.add("is-done")});
}

/* errors filter */
function setupFilter(){
  var f=document.getElementById("err-filter");if(!f)return;
  var items=[].slice.call(document.querySelectorAll(".err"));
  var cnt=document.getElementById("err-count");
  function run(){var q=f.value.toLowerCase().trim(),n=0;
    items.forEach(function(e){var show=!q||e.textContent.toLowerCase().indexOf(q)>=0;e.hidden=!show;if(show)n++});
    if(cnt)cnt.textContent=n+" of "+items.length+" shown"}
  f.addEventListener("input",run);run();
}

function loadScript(src,cb){var s=document.createElement("script");s.src=src;s.onload=cb;s.defer=true;document.head.appendChild(s)}
function renderMath(){
  if(typeof renderMathInElement!=="function")return;
  renderMathInElement(document.querySelector("main")||document.body,{delimiters:[{left:"\\[",right:"\\]",display:true},{left:"\\(",right:"\\)",display:false}],throwOnError:false});
}
function highlight(){
  if(!window.hljs)return;
  document.querySelectorAll("pre code").forEach(function(c){
    if(c.closest("pre.out"))return;
    if(c.closest("pre.cmd")&&c.className.indexOf("language-")<0)c.className+=" language-bash";
    if(c.className.indexOf("language-")>=0||c.closest(".walk,pre.frag,pre.cmd"))try{window.hljs.highlightElement(c)}catch(e){}
  });
}

document.addEventListener("DOMContentLoaded",function(){
  setupTheme();setupDone();setupFilter();setupWalk();
  setupCode();setupCodeCopy();
  var CDN="https://cdn.jsdelivr.net/npm/";
  loadScript(CDN+"@highlightjs/cdn-assets@11.9.0/highlight.min.js",highlight);
  if(document.querySelector("main")){
    loadScript(CDN+"katex@0.16.11/dist/katex.min.js",function(){
      loadScript(CDN+"katex@0.16.11/dist/contrib/auto-render.min.js",renderMath)});
  }
});
})();
