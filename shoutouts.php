<style>
/* Shout Outs, drawn as a Windows 10 app: a window with a title bar, a
   Settings-style navigation pane, Segoe UI, square flat controls and the blue
   accent. Light by default; dark when FPP or the browser is in dark mode.
   Everything is scoped to #shoutouts so FPP's own pages are untouched. */
#shoutouts {
    --w-accent: #0078d7; --w-accent-hover: #006cc1; --w-accent-press: #005a9e;
    --w-bg: #ffffff; --w-pane: #f2f2f2; --w-chrome: #ffffff; --w-text: #000000; --w-sub: #5d5d5d;
    --w-line: #cccccc; --w-field: #ffffff; --w-field-border: #999999; --w-field-hover: #666666;
    --w-btn: #cccccc; --w-btn-hover-border: #7a7a7a; --w-btn-press: #999999;
    --w-hover: rgba(0, 0, 0, .1); --w-press: rgba(0, 0, 0, .2); --w-control: #333333;
    --w-smoke: rgba(255, 255, 255, .6); --w-toast: #f2f2f2;
    font-family: "Segoe UI", "Segoe UI Web (West European)", -apple-system, BlinkMacSystemFont, system-ui, "Helvetica Neue", Arial, sans-serif;
    font-size: 15px; line-height: 1.35; color: var(--w-text);
    max-width: 1180px; margin: 8px auto 16px;
    -webkit-font-smoothing: antialiased;
}
html[data-bs-theme=dark] #shoutouts, #shoutouts.w-dark {
    --w-bg: #1f1f1f; --w-pane: #2b2b2b; --w-chrome: #000000; --w-text: #ffffff; --w-sub: #a6a6a6;
    --w-line: #3d3d3d; --w-field: #1f1f1f; --w-field-border: #8a8a8a; --w-field-hover: #c6c6c6;
    --w-btn: #333333; --w-btn-hover-border: #858585; --w-btn-press: #666666;
    --w-hover: rgba(255, 255, 255, .1); --w-press: rgba(255, 255, 255, .2); --w-control: #ffffff;
    --w-smoke: rgba(0, 0, 0, .6); --w-toast: #1f1f1f;
}
#shoutouts *, #shoutouts *::before, #shoutouts *::after { box-sizing: border-box; }
#shoutouts [hidden] { display: none !important; }

/* The window */
#shoutouts .w-window { background: var(--w-bg); border: 1px solid var(--w-accent); box-shadow: 0 7px 30px rgba(0, 0, 0, .3); display: flex; flex-direction: column; min-height: 640px; }
#shoutouts .w-window.w-max { position: fixed; inset: 0; z-index: 1999; min-height: 0; border: 0; }
#shoutouts .w-window.w-min { min-height: 0; }
#shoutouts .w-window.w-min .w-body { display: none; }
#shoutouts .w-titlebar { height: 32px; display: flex; align-items: center; background: var(--w-chrome); user-select: none; flex-shrink: 0; }
#shoutouts .w-titlebar .w-appicon { width: 16px; height: 16px; margin: 0 8px 0 12px; color: var(--w-accent); }
#shoutouts .w-titlebar .w-title { font-size: 12px; flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
#shoutouts .w-caption { width: 46px; height: 32px; border: 0; background: transparent; color: var(--w-text); display: grid; place-items: center; cursor: default; padding: 0; }
#shoutouts .w-caption:hover { background: var(--w-hover); }
#shoutouts .w-caption:active { background: var(--w-press); }
#shoutouts .w-caption.w-close:hover { background: #e81123; color: #fff; }
#shoutouts .w-caption.w-close:active { background: #f1707a; color: #000; }
#shoutouts .w-caption svg { width: 10px; height: 10px; }
#shoutouts .w-body { flex: 1; display: flex; min-height: 0; }

/* Navigation pane */
#shoutouts .w-nav { width: 280px; background: var(--w-pane); flex-shrink: 0; display: flex; flex-direction: column; transition: width .15s ease-out; overflow: hidden; }
#shoutouts .w-nav button { display: flex; align-items: center; gap: 0; width: 100%; height: 40px; border: 0; background: transparent; color: var(--w-text); font: inherit; text-align: left; padding: 0; position: relative; cursor: default; white-space: nowrap; }
#shoutouts .w-nav button:hover { background: var(--w-hover); }
#shoutouts .w-nav button:active { background: var(--w-press); }
#shoutouts .w-nav button svg { width: 48px; height: 16px; flex-shrink: 0; }
#shoutouts .w-nav .w-navitem[aria-current=page]::before { content: ""; position: absolute; left: 0; top: 8px; bottom: 8px; width: 4px; background: var(--w-accent); }
#shoutouts .w-nav .w-navitem[aria-current=page] svg { color: var(--w-accent); }
#shoutouts .w-nav .w-apptitle { font-size: 15px; font-weight: 600; height: 48px; display: flex; align-items: center; padding-left: 0; white-space: nowrap; }
#shoutouts .w-nav .w-group { font-size: 12px; color: var(--w-sub); padding: 16px 16px 6px; white-space: nowrap; }
#shoutouts .w-nav .w-badge { margin-left: auto; margin-right: 14px; min-width: 20px; padding: 0 6px; border-radius: 10px; background: var(--w-accent); color: #fff; font-size: 12px; line-height: 20px; text-align: center; }
#shoutouts .w-nav .w-badge:empty { display: none; }
#shoutouts .w-window.w-compact .w-nav { width: 48px; }
#shoutouts .w-window.w-compact .w-nav .w-group, #shoutouts .w-window.w-compact .w-nav .w-badge, #shoutouts .w-window.w-compact .w-nav .w-apptitle span { visibility: hidden; }
#shoutouts .w-window.w-compact .w-nav .w-group { display: none; }

/* Content */
#shoutouts .w-content { flex: 1; min-width: 0; overflow: auto; padding: 4px 32px 32px; container-type: inline-size; }
#shoutouts .w-page[hidden] { display: none; }
#shoutouts .w-page > h1 { font-size: 28px; font-weight: 300; margin: 10px 0 18px; display: flex; align-items: baseline; gap: 14px; line-height: 1.2; }
#shoutouts h2 { font-size: 20px; font-weight: 400; margin: 28px 0 10px; }
#shoutouts h2:first-child { margin-top: 4px; }
#shoutouts p { margin: 0 0 10px; }
#shoutouts .w-sub { color: var(--w-sub); font-size: 13px; }
#shoutouts .w-saved { font-size: 13px; color: var(--w-sub); opacity: 0; transition: opacity .3s; font-weight: 400; }
#shoutouts .w-saved.show { opacity: 1; }
#shoutouts .w-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
#shoutouts .w-stack { display: flex; flex-direction: column; gap: 6px; margin-bottom: 18px; max-width: 520px; }
#shoutouts .w-stack > label:first-child, #shoutouts .w-label { font-size: 15px; }
#shoutouts .w-two { display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: 32px; align-items: start; }
#shoutouts .w-cols { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 0 32px; max-width: 760px; }
#shoutouts .w-error { color: #e81123; }
#shoutouts hr { border: 0; border-top: 1px solid var(--w-line); margin: 20px 0; }

/* Buttons */
#shoutouts .w-btn { font: inherit; font-size: 15px; min-width: 120px; height: 32px; padding: 0 12px; border: 2px solid transparent; background: var(--w-btn); color: var(--w-text); border-radius: 0; cursor: default; white-space: nowrap; }
#shoutouts .w-btn:hover { border-color: var(--w-btn-hover-border); }
#shoutouts .w-btn:active { background: var(--w-btn-press); border-color: transparent; }
#shoutouts .w-btn:focus-visible { outline: 2px dotted var(--w-text); outline-offset: 1px; }
#shoutouts .w-btn.w-accent { background: var(--w-accent); color: #fff; }
#shoutouts .w-btn.w-accent:hover { border-color: var(--w-accent-press); background: var(--w-accent-hover); }
#shoutouts .w-btn.w-accent:active { background: var(--w-accent-press); }
#shoutouts .w-btn:disabled { opacity: .45; border-color: transparent; }
#shoutouts .w-btn.w-small { min-width: 0; height: 28px; font-size: 14px; padding: 0 9px; }
#shoutouts .w-icon { min-width: 32px; width: 32px; padding: 0; display: inline-grid; place-items: center; background: transparent; }
#shoutouts .w-icon:hover { background: var(--w-hover); border-color: transparent; }
#shoutouts .w-icon:active { background: var(--w-press); }
#shoutouts .w-icon svg { width: 16px; height: 16px; }
#shoutouts .w-link { font: inherit; background: none; border: 0; padding: 0; color: var(--w-accent); cursor: pointer; }
#shoutouts .w-link:hover { text-decoration: underline; color: var(--w-text); }
#shoutouts .w-filebtn { display: inline-flex; align-items: center; }
#shoutouts .w-filebtn input { display: none; }

/* Text boxes and combo boxes */
#shoutouts input[type=text], #shoutouts input[type=password], #shoutouts input[type=number], #shoutouts textarea, #shoutouts select {
    font: inherit; font-size: 15px; color: var(--w-text); background: var(--w-field); border: 2px solid var(--w-field-border);
    border-radius: 0; padding: 3px 8px; min-height: 32px; outline: none; box-shadow: none; width: 100%; max-width: 100%; }
#shoutouts input:hover, #shoutouts textarea:hover, #shoutouts select:hover { border-color: var(--w-field-hover); }
#shoutouts input:focus, #shoutouts textarea:focus, #shoutouts select:focus { border-color: var(--w-accent); }
#shoutouts input[type=text]:focus, #shoutouts input[type=password]:focus, #shoutouts input[type=number]:focus, #shoutouts textarea:focus { background: #fff; color: #000; }
#shoutouts textarea { min-height: 96px; resize: vertical; padding: 6px 8px; }
#shoutouts select { -webkit-appearance: none; appearance: none; padding-right: 32px; cursor: default;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 12'%3E%3Cpath d='M1 4l5 5 5-5' fill='none' stroke='%23888' stroke-width='1.3'/%3E%3C/svg%3E");
    background-repeat: no-repeat; background-position: right 10px center; background-size: 12px; }
#shoutouts select option { background: var(--w-bg); color: var(--w-text); }
#shoutouts input[type=number] { width: 120px; }

/* Toggle switch */
#shoutouts .w-toggle { display: inline-flex; align-items: center; gap: 12px; cursor: default; user-select: none; }
#shoutouts .w-toggle input { -webkit-appearance: none; appearance: none; width: 44px; height: 20px; margin: 0; border: 2px solid var(--w-control); border-radius: 10px; background: transparent; position: relative; flex-shrink: 0; cursor: default; }
#shoutouts .w-toggle input::after { content: ""; position: absolute; top: 3px; left: 3px; width: 10px; height: 10px; border-radius: 50%; background: var(--w-control); transition: left .1s ease-out; }
#shoutouts .w-toggle input:hover { border-color: var(--w-text); }
#shoutouts .w-toggle input:checked { background: var(--w-accent); border-color: var(--w-accent); }
#shoutouts .w-toggle input:checked:hover { background: var(--w-accent-hover); border-color: var(--w-accent-hover); }
#shoutouts .w-toggle input:checked::after { left: 27px; background: #fff; }
#shoutouts .w-toggle .w-onoff { min-width: 2em; }

/* Check boxes and radio buttons */
#shoutouts .w-check { display: inline-flex; align-items: center; gap: 8px; min-height: 32px; cursor: default; user-select: none; }
#shoutouts .w-check input[type=checkbox], #shoutouts .w-check input[type=radio] { -webkit-appearance: none; appearance: none; width: 20px; height: 20px; margin: 0; flex-shrink: 0; border: 2px solid var(--w-control); background: transparent; position: relative; cursor: default; }
#shoutouts .w-check input[type=radio] { border-radius: 50%; }
#shoutouts .w-check input:hover { border-color: var(--w-text); }
#shoutouts .w-check input[type=checkbox]:checked { background: var(--w-accent); border-color: var(--w-accent); }
#shoutouts .w-check input[type=checkbox]:checked::after { content: ""; position: absolute; left: 5px; top: 1px; width: 6px; height: 11px; border: solid #fff; border-width: 0 2px 2px 0; transform: rotate(45deg); }
#shoutouts .w-check input[type=radio]:checked { border-color: var(--w-accent); }
#shoutouts .w-check input[type=radio]:checked::after { content: ""; position: absolute; inset: 3px; border-radius: 50%; background: var(--w-control); }
#shoutouts .w-checks { display: flex; flex-wrap: wrap; gap: 0 24px; max-height: 260px; overflow: auto; margin-bottom: 8px; }

/* Sliders */
#shoutouts input[type=range] { -webkit-appearance: none; appearance: none; width: 100%; max-width: 300px; height: 32px; background: transparent; margin: 0; cursor: default; --fill: 50%; }
#shoutouts input[type=range]::-webkit-slider-runnable-track { height: 2px; background: linear-gradient(to right, var(--w-accent) var(--fill), var(--w-field-border) var(--fill)); }
#shoutouts input[type=range]::-moz-range-track { height: 2px; background: linear-gradient(to right, var(--w-accent) var(--fill), var(--w-field-border) var(--fill)); }
#shoutouts input[type=range]::-webkit-slider-thumb { -webkit-appearance: none; width: 8px; height: 24px; border-radius: 4px; background: var(--w-accent); border: 0; margin-top: -11px; }
#shoutouts input[type=range]::-moz-range-thumb { width: 8px; height: 24px; border-radius: 4px; background: var(--w-accent); border: 0; }
#shoutouts input[type=range]:hover::-webkit-slider-thumb { background: var(--w-text); }
#shoutouts input[type=range]:hover::-moz-range-thumb { background: var(--w-text); }
#shoutouts input[type=color] { -webkit-appearance: none; appearance: none; width: 60px; height: 32px; padding: 2px; border: 2px solid var(--w-field-border); background: var(--w-field); border-radius: 0; cursor: default; }
#shoutouts input[type=color]:hover { border-color: var(--w-field-hover); }
#shoutouts input[type=color]::-webkit-color-swatch-wrapper { padding: 0; }
#shoutouts input[type=color]::-webkit-color-swatch { border: 0; }
#shoutouts input[type=color]::-moz-color-swatch { border: 0; }

/* Status bar, lists, faces table */
#shoutouts .w-status { display: flex; align-items: center; gap: 12px; padding: 10px 14px; background: var(--w-pane); border-left: 4px solid var(--w-accent); margin-bottom: 18px; }
#shoutouts .w-status[data-state=playing] { border-left-color: #10893e; }
#shoutouts .w-status[data-state=next] { border-left-color: #ffb900; }
#shoutouts .w-status[data-state=held] { border-left-color: var(--w-field-border); }
#shoutouts .w-status .w-statetext { flex: 1; min-width: 0; overflow-wrap: anywhere; }
#shoutouts .w-warn { display: flex; gap: 10px; align-items: flex-start; padding: 10px 14px; background: #fff4ce; color: #000; margin-bottom: 18px; }
#shoutouts .w-warn svg { width: 16px; height: 16px; flex-shrink: 0; margin-top: 2px; color: #9d5d00; }
#shoutouts .w-list { list-style: none; margin: 0; padding: 0; border-top: 1px solid var(--w-line); }
#shoutouts .w-item { display: flex; gap: 12px; align-items: center; padding: 8px 8px 8px 12px; border-bottom: 1px solid var(--w-line); position: relative; }
#shoutouts .w-item:hover { background: var(--w-hover); }
#shoutouts .w-item::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 4px; }
#shoutouts .w-item[data-state=next]::before { background: #ffb900; }
#shoutouts .w-item[data-state=playing]::before { background: #10893e; }
#shoutouts .w-item[data-state=failed]::before { background: #e81123; }
#shoutouts .w-item .w-words { overflow-wrap: anywhere; }
#shoutouts .w-item .w-text { flex: 1; min-width: 0; }
#shoutouts .w-item .w-actions { display: flex; gap: 2px; flex-wrap: wrap; justify-content: flex-end; align-items: center; }
#shoutouts .w-item[data-hold=true] .w-words { color: var(--w-sub); font-style: italic; }
#shoutouts .w-empty { color: var(--w-sub); padding: 14px 0; }
#shoutouts table.w-table { border-collapse: collapse; width: 100%; max-width: 760px; margin-bottom: 10px; }
#shoutouts table.w-table th { font-weight: 600; font-size: 13px; color: var(--w-sub); text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--w-line); }
#shoutouts table.w-table td { padding: 6px 8px; border-bottom: 1px solid var(--w-line); }
#shoutouts table.w-table tr:hover td { background: var(--w-hover); }
#shoutouts .w-preview { background: #000; padding: 8px; }
#shoutouts .w-preview canvas { display: block; max-width: 100%; }
#shoutouts .w-chip { font: inherit; font-size: 14px; border: 1px solid var(--w-field-border); background: transparent; color: var(--w-text); padding: 2px 10px; cursor: default; }
#shoutouts .w-chip:hover { background: var(--w-hover); border-color: var(--w-field-hover); }
#shoutouts pre.w-log { font-family: Consolas, "Cascadia Mono", Menlo, monospace; font-size: 13px; white-space: pre-wrap; margin: 0; padding: 12px; background: var(--w-pane); max-height: 480px; overflow: auto; }

/* Pivot (Windows 10 tabs) */
#shoutouts .w-pivot { display: flex; gap: 24px; margin: 0 0 10px; }
#shoutouts .w-pivot button { font: inherit; font-size: 15px; background: none; border: 0; padding: 4px 0 6px; color: var(--w-sub); cursor: default; border-bottom: 2px solid transparent; }
#shoutouts .w-pivot button:hover { color: var(--w-text); }
#shoutouts .w-pivot button[aria-selected=true] { color: var(--w-text); font-weight: 600; border-bottom-color: var(--w-accent); }
#shoutouts .w-note { display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap; padding: 6px 10px; background: var(--w-pane); font-size: 13px; color: var(--w-sub); margin-top: 6px; }

/* Indeterminate progress: the running dots */
#shoutouts .w-progress { position: relative; height: 4px; width: 200px; overflow: hidden; display: inline-block; vertical-align: middle; }
#shoutouts .w-progress[hidden] { display: none; }
#shoutouts .w-progress i { position: absolute; top: 0; left: -8px; width: 4px; height: 4px; border-radius: 50%; background: var(--w-accent); animation: w-dots 2.6s infinite cubic-bezier(.2, .7, .8, .3); }
#shoutouts .w-progress i:nth-child(2) { animation-delay: .15s; }
#shoutouts .w-progress i:nth-child(3) { animation-delay: .3s; }
#shoutouts .w-progress i:nth-child(4) { animation-delay: .45s; }
#shoutouts .w-progress i:nth-child(5) { animation-delay: .6s; }
@keyframes w-dots { 0% { left: -8px; opacity: 1; } 40% { left: 45%; } 60% { left: 55%; } 85% { left: 100%; opacity: 1; } 86%, 100% { left: 100%; opacity: 0; } }

/* Content dialog */
#shoutouts .w-smoke { position: fixed; inset: 0; background: var(--w-smoke); z-index: 2100; display: grid; place-items: center; }
#shoutouts .w-dialog { background: var(--w-bg); color: var(--w-text); border: 1px solid var(--w-accent); min-width: 320px; max-width: 548px; padding: 18px 24px 24px; box-shadow: 0 7px 30px rgba(0, 0, 0, .35); }
#shoutouts .w-dialog h3 { font-size: 20px; font-weight: 400; margin: 0 0 12px; }
#shoutouts .w-dialog p { margin: 0 0 24px; overflow-wrap: anywhere; }
#shoutouts .w-dialog .w-row { justify-content: flex-end; }
#shoutouts .w-dialog .w-btn { flex: 1; }

/* Toast notifications */
#shoutouts .w-toasts { position: fixed; right: 16px; bottom: 16px; z-index: 2200; display: flex; flex-direction: column; gap: 8px; }
#shoutouts .w-toast { width: 364px; max-width: calc(100vw - 32px); background: var(--w-toast); color: var(--w-text); border: 1px solid var(--w-line); box-shadow: 0 4px 16px rgba(0, 0, 0, .3); padding: 12px 14px 14px; animation: w-in .25s ease-out; }
#shoutouts .w-toast .w-toasthead { display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--w-sub); margin-bottom: 6px; }
#shoutouts .w-toast .w-toasthead svg { width: 16px; height: 16px; color: var(--w-accent); }
#shoutouts .w-toast .w-toastbody { overflow-wrap: anywhere; }
#shoutouts .w-toast.w-bad .w-toasthead svg { color: #e81123; }
@keyframes w-in { from { transform: translateX(110%); } to { transform: none; } }

@container (max-width: 760px) {
    #shoutouts .w-two { grid-template-columns: 1fr; }
    #shoutouts .w-two .w-preview { max-width: 300px; }
}
@media (max-width: 700px) {
    #shoutouts .w-content { padding: 4px 14px 24px; }
}
</style>

<div id="shoutouts">
  <svg width="0" height="0" style="position:absolute" aria-hidden="true">
    <defs>
      <symbol id="i-app" viewBox="0 0 16 16"><path d="M2 2.5h12v8H8l-3.5 3v-3H2z" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/><path d="M5 5.5h6M5 7.8h4" stroke="currentColor" stroke-width="1.2"/></symbol>
      <symbol id="i-menu" viewBox="0 0 16 16"><path d="M1 3.5h14M1 8h14M1 12.5h14" stroke="currentColor" stroke-width="1.2"/></symbol>
      <symbol id="i-home" viewBox="0 0 16 16"><path d="M1.5 8L8 2l6.5 6M3.5 6.5V14h3.5v-4h2v4h3.5V6.5" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></symbol>
      <symbol id="i-history" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6.4" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M8 4v4.3l2.8 1.7" fill="none" stroke="currentColor" stroke-width="1.2"/></symbol>
      <symbol id="i-mic" viewBox="0 0 16 16"><rect x="5.5" y="1.5" width="5" height="8.5" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M3 7.5a5 5 0 0 0 10 0M8 12.5V15M5.5 15h5" fill="none" stroke="currentColor" stroke-width="1.2"/></symbol>
      <symbol id="i-tree" viewBox="0 0 16 16"><path d="M8 1L3 7h2.5L2 12h12l-3.5-5H13z" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/><path d="M8 12v3" stroke="currentColor" stroke-width="1.2"/><circle cx="6.6" cy="8.3" r=".7" fill="currentColor"/><circle cx="9.4" cy="8.3" r=".7" fill="currentColor"/></symbol>
      <symbol id="i-calendar" viewBox="0 0 16 16"><rect x="1.5" y="2.5" width="13" height="12" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M1.5 6h13M4.5 1v3M11.5 1v3" stroke="currentColor" stroke-width="1.2"/><path d="M4.5 9h2M9.5 9h2M4.5 12h2" stroke="currentColor" stroke-width="1.2"/></symbol>
      <symbol id="i-spark" viewBox="0 0 16 16"><path d="M8 1.5l1.6 4.9 4.9 1.6-4.9 1.6L8 14.5l-1.6-4.9L1.5 8l4.9-1.6z" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></symbol>
      <symbol id="i-send" viewBox="0 0 16 16"><path d="M1.5 7.5L14.5 1.5 11 14.5 7.5 9.5zM7.5 9.5L14.5 1.5" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></symbol>
      <symbol id="i-list" viewBox="0 0 16 16"><path d="M5 3.5h10M5 8h10M5 12.5h10" stroke="currentColor" stroke-width="1.2"/><path d="M1.5 3.5h1M1.5 8h1M1.5 12.5h1" stroke="currentColor" stroke-width="1.6"/></symbol>
      <symbol id="i-play" viewBox="0 0 16 16"><path d="M4 2.2v11.6L13.5 8z" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></symbol>
      <symbol id="i-up" viewBox="0 0 16 16"><path d="M8 14V2.5M3 7.5l5-5 5 5" fill="none" stroke="currentColor" stroke-width="1.2"/></symbol>
      <symbol id="i-down" viewBox="0 0 16 16"><path d="M8 2v11.5M3 8.5l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.2"/></symbol>
      <symbol id="i-delete" viewBox="0 0 16 16"><path d="M2 3.5h12M6 3.5V1.5h4v2M3.5 3.5l.8 11h7.4l.8-11M6.5 6v6M9.5 6v6" fill="none" stroke="currentColor" stroke-width="1.2"/></symbol>
      <symbol id="i-pause" viewBox="0 0 16 16"><path d="M5 2.5v11M11 2.5v11" stroke="currentColor" stroke-width="1.6"/></symbol>
      <symbol id="i-redo" viewBox="0 0 16 16"><path d="M13.5 8A5.5 5.5 0 1 1 11.6 3.8M12 1v3.5H8.5" fill="none" stroke="currentColor" stroke-width="1.2"/></symbol>
      <symbol id="i-warn" viewBox="0 0 16 16"><path d="M8 1.5L15 14H1z" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/><path d="M8 6v4.2M8 11.5v1.3" stroke="currentColor" stroke-width="1.3"/></symbol>
      <symbol id="i-min" viewBox="0 0 10 10"><path d="M0 5.5h10" stroke="currentColor" stroke-width="1"/></symbol>
      <symbol id="i-max" viewBox="0 0 10 10"><rect x=".5" y=".5" width="9" height="9" fill="none" stroke="currentColor" stroke-width="1"/></symbol>
      <symbol id="i-restore" viewBox="0 0 10 10"><rect x=".5" y="2.5" width="7" height="7" fill="none" stroke="currentColor" stroke-width="1"/><path d="M2.5 2.5V.5h7v7h-2" fill="none" stroke="currentColor" stroke-width="1"/></symbol>
      <symbol id="i-close" viewBox="0 0 10 10"><path d="M0 0l10 10M10 0L0 10" stroke="currentColor" stroke-width="1"/></symbol>
    </defs>
  </svg>

  <div class="w-window" id="w-window">
    <div class="w-titlebar">
      <svg class="w-appicon"><use href="#i-app"/></svg>
      <span class="w-title">Shout Outs</span>
      <button type="button" class="w-caption" id="w-min" title="Minimize"><svg><use href="#i-min"/></svg></button>
      <button type="button" class="w-caption" id="w-max" title="Maximize"><svg><use href="#i-max"/></svg></button>
      <button type="button" class="w-caption w-close" id="w-close" title="Close"><svg><use href="#i-close"/></svg></button>
    </div>
    <div class="w-body">
      <nav class="w-nav">
        <button type="button" id="w-hamburger" title="Navigation"><svg><use href="#i-menu"/></svg></button>
        <div class="w-apptitle"><span style="padding-left:16px">Shout Outs</span></div>
        <button type="button" class="w-navitem" data-page="home"><svg><use href="#i-home"/></svg>Home<span class="w-badge" id="w-qbadge"></span></button>
        <button type="button" class="w-navitem" data-page="played"><svg><use href="#i-history"/></svg>Played</button>
        <div class="w-group">Settings</div>
        <button type="button" class="w-navitem" data-page="voice"><svg><use href="#i-mic"/></svg>Voice</button>
        <button type="button" class="w-navitem" data-page="ai"><svg><use href="#i-spark"/></svg>AI writer</button>
        <button type="button" class="w-navitem" data-page="faces"><svg><use href="#i-tree"/></svg>Singing faces</button>
        <button type="button" class="w-navitem" data-page="when"><svg><use href="#i-calendar"/></svg>When they play</button>
        <button type="button" class="w-navitem" data-page="telegram"><svg><use href="#i-send"/></svg>Telegram</button>
        <button type="button" class="w-navitem" data-page="activity"><svg><use href="#i-list"/></svg>Activity</button>
      </nav>

      <main class="w-content">
        <!-- Home: new shout-out and the queue -->
        <section class="w-page" data-page="home">
          <h1>Home</h1>
          <div class="w-warn" id="so-warn" hidden><svg><use href="#i-warn"/></svg><span id="so-warntext"></span></div>
          <div class="w-status" id="so-status">
            <span class="w-statetext" id="so-state">Loading…</span>
            <label class="w-toggle"><input type="checkbox" id="so-armed"><span class="w-onoff">Off</span></label>
          </div>
          <div class="w-sub" style="margin:-10px 0 18px">When it's on, queued shout-outs play in the gaps between songs.</div>

          <div class="w-two">
            <div>
              <h2>New shout-out</h2>
              <div class="w-pivot" role="tablist">
                <button type="button" role="tab" id="so-mode-exact" aria-selected="true">Say exactly this</button>
                <button type="button" role="tab" id="so-mode-write" aria-selected="false">Write it for me</button>
              </div>
              <textarea id="so-text" maxlength="1000" placeholder="Merry Christmas to the Johnson family, all the way from Ohio!"></textarea>
              <div class="w-note" id="so-writtennote" hidden><span id="so-writtenfrom"></span><button type="button" class="w-link" id="so-another">Try another</button></div>
              <div class="w-note" id="so-nokey" hidden><span>Claude writes shout-outs for you from an instruction. Add a Claude API key under <button type="button" class="w-link" id="so-gotoai">AI writer</button> first.</span></div>
              <div class="w-row" style="margin:8px 0 12px" id="so-chips">
                <button type="button" class="w-chip" data-text="Merry Christmas to ">Merry Christmas to…</button>
                <button type="button" class="w-chip" data-text="Happy birthday, ">Happy birthday…</button>
                <button type="button" class="w-chip" data-text="Welcome to the show, ">Welcome…</button>
                <button type="button" class="w-chip" data-text="A big shout-out to ">A big shout-out to…</button>
                <span class="w-sub" id="so-count" style="margin-left:auto">0 / 1000</span>
              </div>
              <div class="w-row">
                <select id="so-voice-once" style="max-width:260px"></select>
                <button type="button" class="w-btn w-accent" id="so-add">Add to queue</button>
                <button type="button" class="w-btn" id="so-addhold" title="Make it now, play it only when you release it">Add and hold</button>
                <button type="button" class="w-btn w-accent" id="so-write" hidden title="Claude writes it; you check it before it's queued">Write it</button>
                <button type="button" class="w-btn" id="so-writequeue" hidden title="Claude writes it and it goes straight into the queue">Write and queue</button>
              </div>
              <div class="w-row" style="min-height:28px; margin-top:6px">
                <span class="w-progress" id="so-busy" hidden><i></i><i></i><i></i><i></i><i></i></span>
                <span id="so-addmsg" class="w-sub"></span>
              </div>

            </div>
            <div>
              <h2>Preview</h2>
              <div class="w-preview"><canvas class="so-canvas" width="280" height="300"></canvas></div>
              <p class="w-sub" style="margin-top:8px" id="so-previewnote">Press <svg style="width:12px;height:12px;vertical-align:-1px"><use href="#i-play"/></svg> on a shout-out to hear it and watch the face talk.</p>
            </div>
          </div>
          <h2>Queue <span class="w-sub" id="so-qcount"></span></h2>
          <ul class="w-list" id="so-queue"></ul>
          <div class="w-empty" id="so-qempty">Nothing queued. Shout-outs play one per break, in this order.</div>
        </section>

        <!-- Played -->
        <section class="w-page" data-page="played" hidden>
          <h1>Played</h1>
          <div class="w-row" style="justify-content:space-between; margin-bottom:12px">
            <span class="w-sub">The last 100 shout-outs that played.</span>
            <button type="button" class="w-btn" id="so-clearhist">Clear all</button>
          </div>
          <ul class="w-list" id="so-history"></ul>
          <div class="w-empty" id="so-hempty">None yet.</div>
        </section>

        <!-- Voice -->
        <section class="w-page" data-page="voice" hidden>
          <h1>Voice <span class="w-saved">Saved</span></h1>
          <h2>ElevenLabs account</h2>
          <div class="w-stack">
            <label for="so-key">API key</label>
            <div class="w-row" style="flex-wrap:nowrap"><input type="password" id="so-key" autocomplete="off" placeholder="sk_…">
              <button type="button" class="w-btn w-accent" id="so-savekey" style="min-width:80px">Save</button>
              <button type="button" class="w-btn" id="so-delkey" style="min-width:80px">Remove</button></div>
            <span class="w-sub" id="so-keystate"></span>
            <span class="w-sub" id="so-usage"></span>
          </div>
          <h2>How it sounds</h2>
          <div class="w-stack">
            <label for="so-voice">Voice</label>
            <div class="w-row" style="flex-wrap:nowrap"><select id="so-voice"></select>
              <button type="button" class="w-btn w-icon" id="so-voicesample" title="Play ElevenLabs' sample of this voice"><svg><use href="#i-play"/></svg></button></div>
            <span class="w-sub">The default for new shout-outs. You can pick another for a single one on Home.</span>
          </div>
          <div class="w-stack">
            <label for="so-model">Model</label>
            <select id="so-model" data-key="modelId"></select>
            <span class="w-sub">ElevenLabs recommends Eleven v4: it handles names and numbers best. Flash models are faster and cost less. After changing it, use Redo voice on a queued shout-out to hear the difference.</span>
          </div>
          <div class="w-cols">
            <div class="w-stack"><span class="w-label">Stability <span class="w-sub" data-show="stability"></span></span><input type="range" min="0" max="1" step="0.05" data-key="stability"><span class="w-sub">Low: more expressive. High: steadier.</span></div>
            <div class="w-stack"><span class="w-label">Similarity <span class="w-sub" data-show="similarity"></span></span><input type="range" min="0" max="1" step="0.05" data-key="similarity"></div>
            <div class="w-stack"><span class="w-label">Style <span class="w-sub" data-show="style"></span></span><input type="range" min="0" max="1" step="0.05" data-key="style"><span class="w-sub">More character; can sound less clear.</span></div>
            <div class="w-stack"><span class="w-label">Speed <span class="w-sub" data-show="speed"></span></span><input type="range" min="0.7" max="1.2" step="0.05" data-key="speed"></div>
            <div class="w-stack"><span class="w-label">Volume <span class="w-sub" data-show="levelDb"></span></span><input type="range" min="-30" max="-8" step="1" data-key="levelDb"><span class="w-sub">-16 suits most shows. Raise it if songs drown it out on the radio.</span></div>
          </div>
        
          <h2>Pronunciations</h2>
          <p class="w-sub" style="max-width:760px">When the voice says a name wrong, write how it should sound. Every shout-out uses these respellings when its voice is made; the text you see stays as you typed it. Then press Redo voice on the shout-out.</p>
          <table class="w-table"><thead><tr><th>Word or name</th><th>Say it like</th><th></th></tr></thead><tbody id="so-pronlist"></tbody></table>
          <div class="w-empty" id="so-pronempty" style="padding-top:4px">None yet. Examples: Diffenderfer → Diff-en-der-fer, Lainey → Lay-nee, Siobhan → Shi-vawn.</div>
          <div class="w-row" style="max-width:760px">
            <input type="text" id="so-pronword" placeholder="Diffenderfer" style="flex:1; min-width:140px">
            <input type="text" id="so-pronsay" placeholder="Diff-en-der-fer" style="flex:1; min-width:140px">
            <button type="button" class="w-btn w-accent" id="so-pronadd" style="min-width:80px">Add</button>
          </div>
          <p class="w-sub" style="max-width:760px; margin-top:8px">Tips: split it into syllables with hyphens, spell sounds plainly (Kay-lee, not Kaylee), and use capitals for the stressed part (DIFF-en-der-fer). With Eleven v4 you can also give IPA between slashes, like /ˈdɪfəndɚfɚ/.</p>
        </section>

        <!-- AI writer -->
        <section class="w-page" data-page="ai" hidden>
          <h1>AI writer <span class="w-saved">Saved</span></h1>
          <p class="w-sub" style="max-width:760px">Instead of typing a shout-out word for word, say what it should do ("welcome the Johnson family to the show and thank them") and Claude writes it. Use "Write it for me" on Home, or /write in Telegram.</p>

          <h2>Claude account</h2>
          <div class="w-stack">
            <label for="so-aikey">Claude API key</label>
            <div class="w-row" style="flex-wrap:nowrap"><input type="password" id="so-aikey" autocomplete="off" placeholder="sk-ant-…">
              <button type="button" class="w-btn w-accent" id="so-aisave" style="min-width:80px">Save</button>
              <button type="button" class="w-btn" id="so-aidelete" style="min-width:80px">Remove</button></div>
            <span class="w-sub" id="so-aikeystate"></span>
          </div>

          <h2>How it writes</h2>
          <div class="w-stack">
            <label for="so-aimodel">Model</label>
            <select id="so-aimodel" data-key="aiModel"></select>
            <span class="w-sub">Claude Opus 5.5 writes the best shout-outs. Each one costs well under a cent.</span>
          </div>
          <div class="w-stack"><label>Show name</label><input type="text" data-key="aiShowName" placeholder="e.g. Kemp Family Lights"><span class="w-sub">Optional. Claude may mention it.</span></div>
          <div class="w-stack"><label>Who's talking</label><input type="text" data-key="aiSpeaker"><span class="w-sub">e.g. a singing Christmas tree, a talking pumpkin, Santa's elf.</span></div>
          <div class="w-stack"><label>Style notes</label><textarea data-key="aiStyle" style="min-height:70px" placeholder="e.g. Rhyme when you can. Mention our hot cocoa stand. Never longer than 25 words."></textarea></div>
        </section>

        <!-- Singing faces -->
        <section class="w-page" data-page="faces" hidden>
          <h1>Singing faces <span class="w-saved">Saved</span></h1>
          <p class="w-sub" style="max-width:760px">Each face is an FPP model with a face definition from xLights (the node-range kind singing trees, pumpkins and faces use). Every face listed mouths every shout-out.</p>
          <table class="w-table"><thead><tr><th>FPP model</th><th>xLights model / face</th><th></th></tr></thead><tbody id="so-facelist"></tbody></table>
          <div class="w-empty" id="so-nofaces">No faces yet: add one below.</div>

          <h2>Add a face</h2>
          <div class="w-row">
            <label class="w-btn w-filebtn">Open xlights_rgbeffects.xml…<input type="file" id="so-xml" accept=".xml"></label>
            <span class="w-sub" id="so-xmlname">It's in your xLights show folder.</span>
          </div>
          <div class="w-cols" id="so-importrow" style="margin-top:14px" hidden>
            <div class="w-stack"><label for="so-xlmodel">xLights model</label><select id="so-xlmodel"></select></div>
            <div class="w-stack"><label for="so-xlface">Face definition</label><select id="so-xlface"></select></div>
            <div class="w-stack"><label for="so-fppmodel">FPP model it plays on</label><select id="so-fppmodel"></select><span class="w-sub">Matched by name; check it.</span></div>
            <div class="w-stack" style="justify-content:flex-end"><button type="button" class="w-btn w-accent" id="so-addface">Add face</button></div>
          </div>

          <h2>Look</h2>
          <div class="w-two">
            <div>
              <div class="w-row" style="gap:24px; margin-bottom:18px">
                <div class="w-stack" style="margin:0"><span class="w-label">Outline</span><input type="color" data-color="outline"></div>
                <div class="w-stack" style="margin:0"><span class="w-label">Second outline</span><input type="color" data-color="outline2"></div>
                <div class="w-stack" style="margin:0"><span class="w-label">Eyes</span><input type="color" data-color="eyes"></div>
                <div class="w-stack" style="margin:0"><span class="w-label">Mouth</span><input type="color" data-color="mouth"></div>
              </div>
              <div class="w-stack"><span class="w-label">Brightness <span class="w-sub" data-show="brightness"></span></span><input type="range" min="5" max="100" step="5" data-key="brightness"></div>
              <div class="w-stack"><span class="w-label">Mouth timing <span class="w-sub" data-show="syncMs"></span></span><input type="range" min="-300" max="300" step="25" data-key="syncMs"><span class="w-sub">If the mouth runs ahead of the voice, move it right (later).</span></div>
              <label class="w-check"><input type="checkbox" data-key="blink"> Blink now and then</label>
              <hr>
              <p>Check a face on the real lights: it steps through every mouth shape, one a second.</p>
              <button type="button" class="w-btn" id="so-test">Show every mouth shape</button>
              <p class="w-sub" style="margin-top:6px">Only while no playlist is running. Takes 11 seconds.</p>
            </div>
            <div class="w-preview"><canvas class="so-canvas" width="280" height="300"></canvas></div>
          </div>
        </section>

        <!-- When they play -->
        <section class="w-page" data-page="when" hidden>
          <h1>When they play <span class="w-saved">Saved</span></h1>
          <div class="w-cols">
            <div class="w-stack"><label>Shout-outs per break</label><input type="number" min="1" max="10" data-key="perBreak"></div>
            <div class="w-stack"><label>Break after every</label><div class="w-row"><input type="number" min="1" max="20" data-key="everySongs"><span>songs</span></div><span class="w-sub">1 = after every song.</span></div>
          </div>
          <div class="w-stack"><label>Not right after items named</label><input type="text" data-key="skipWords"><span class="w-sub">Words, separated by commas, e.g. psa, intro.</span></div>

          <h2>Playlists</h2>
          <p class="w-sub">Only during these playlists. None ticked: any playlist.</p>
          <div class="w-checks" id="so-playlists"></div>

          <h2>The rest of the show during a shout-out</h2>
          <div><label class="w-check"><input type="radio" name="so-rest" value="dark"> Dark, so everyone looks at the faces</label></div>
          <div><label class="w-check"><input type="radio" name="so-rest" value="leave"> Leave it as the last song left it</label></div>

          <h2>Softly light these props too</h2>
          <div class="w-row" style="gap:16px; margin-bottom:6px">
            <input type="color" id="so-glowcolor">
            <input type="range" min="0" max="100" step="5" data-key="glowLevel" style="max-width:220px">
            <span class="w-sub"><span data-show="glowLevel"></span>%</span>
          </div>
          <p class="w-sub">Pixel props only. Don't tick moving heads or other DMX fixtures.</p>
          <div class="w-checks" id="so-glow"></div>

          <h2>Timing</h2>
          <div class="w-cols">
            <div class="w-stack"><label>Face fades in for (ms)</label><input type="number" min="0" max="3000" step="50" data-key="leadMs"></div>
            <div class="w-stack"><label>Hold after the voice (ms)</label><input type="number" min="0" max="3000" step="50" data-key="tailMs"></div>
          </div>
          <hr>
          <p class="w-sub" style="max-width:760px">Shout-outs go into the show with FPP's "Insert Playlist After Current", through a playlist called <b>Shout Outs</b> that this plugin rewrites each time. A viewer request (Remote Falcon) or another plugin that inserts in the same gap goes first; the shout-out then waits for the next gap.</p>
        </section>

        <!-- Telegram -->
        <section class="w-page" data-page="telegram" hidden>
          <h1>Telegram <span class="w-saved">Saved</span></h1>
          <p class="w-sub" style="max-width:760px">Queue shout-outs from your phone: send the bot a message and it's queued, just like typing it on Home. The bot also answers /queue, /status, /on, /off and /voices, and can tell you when a shout-out plays.</p>

          <h2>Bot</h2>
          <div class="w-status" id="so-tgstatus" data-state="held"><span class="w-statetext" id="so-tgstate">No bot yet.</span></div>
          <div class="w-stack">
            <label for="so-tgtoken">Bot token</label>
            <div class="w-row" style="flex-wrap:nowrap"><input type="password" id="so-tgtoken" autocomplete="off" placeholder="123456789:AA…">
              <button type="button" class="w-btn w-accent" id="so-tgsave" style="min-width:80px">Save</button>
              <button type="button" class="w-btn" id="so-tgdelete" style="min-width:80px">Remove</button></div>
            <span class="w-sub" id="so-tgtokenmsg"></span>
          </div>
          <details style="max-width:760px; margin-bottom:18px">
            <summary class="w-link" style="display:inline">How do I make a bot?</summary>
            <ol class="w-sub" style="margin-top:8px">
              <li>In Telegram, open a chat with <b>@BotFather</b> and send <b>/newbot</b>.</li>
              <li>Give it a name (e.g. "Smith Family Lights") and a username ending in "bot".</li>
              <li>BotFather replies with a token like <code>123456789:AAH…</code>. Paste it above and press Save.</li>
            </ol>
            <p class="w-sub">Use a bot made just for Shout Outs. A bot that another plugin already reads (Pay to Play's, for example) can't be shared.</p>
          </details>

          <h2>Who can send shout-outs</h2>
          <p class="w-sub" style="max-width:760px">Only chats you pair here. Anyone else who finds the bot gets a polite no, so nobody else can use your ElevenLabs characters.</p>
          <table class="w-table"><thead><tr><th>Chat</th><th></th></tr></thead><tbody id="so-tgchats"></tbody></table>
          <div class="w-empty" id="so-tgnochats">No chats paired yet.</div>
          <div class="w-row" style="margin-top:6px">
            <button type="button" class="w-btn w-accent" id="so-tgpair">Pair a chat</button>
            <span id="so-tgpaircode" class="w-sub"></span>
          </div>
          <div id="so-tgpairbox" class="w-status" style="margin-top:14px; max-width:760px" hidden>
            <span class="w-statetext">Open <a id="so-tglink" target="_blank" rel="noopener"></a> in Telegram and send this code: <b id="so-tgcode" style="font-size:24px; letter-spacing:3px; margin-left:6px"></b><br>
              <span class="w-sub">It works once, for 15 minutes. To pair a group, add the bot to the group and send <b>/start <span id="so-tgcode2"></span></b> there.</span></span>
          </div>

          <h2>Messages</h2>
          <p style="margin-bottom:2px">When you send the bot a plain message:</p>
          <div><label class="w-check"><input type="radio" name="so-tgplain" value="exact"> Queue it word for word (use /write to have Claude write one)</label></div>
          <div><label class="w-check"><input type="radio" name="so-tgplain" value="write"> Claude writes a shout-out from it (use /say for exact words)</label></div>
          <label class="w-check" style="margin-top:8px"><input type="checkbox" data-key="tgNotify"> Tell paired chats when a shout-out starts playing</label>
        </section>

        <!-- Activity -->
        <section class="w-page" data-page="activity" hidden>
          <h1>Activity</h1>
          <pre class="w-log" id="so-log"></pre>
        </section>
      </main>
    </div>
  </div>
  <div class="w-toasts" id="w-toasts"></div>
</div>

<script>
(function () {
    'use strict';
    const API = 'api/plugin/fpp-plugin-ShoutOuts';
    const PHONEMES = ['AI', 'E', 'etc', 'FV', 'L', 'MBP', 'O', 'U', 'WQ', 'rest'];
    const $ = (id) => document.getElementById(id);
    const root = $('shoutouts');
    const win = $('w-window');
    let state = null;          // last status answer
    let cfg = null;            // settings
    let voices = [];
    let xmlModels = [];        // faces found in an opened xLights layout
    let fppModels = [];
    let playingPreview = null; // {id, track, ...}

    async function call(verb, body) {
        const r = await fetch(API + '/do', { method: 'POST', cache: 'no-store',
            headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(Object.assign({ verb }, body || {})) });
        let a = null;
        try { a = await r.json(); } catch (e) { /* not JSON */ }
        if (!a || !a.ok) throw new Error((a && a.message) || ('The player answered ' + r.status));
        return a;
    }

    function el(tag, attrs, ...kids) {
        const e = document.createElement(tag);
        for (const [k, v] of Object.entries(attrs || {})) {
            if (k === 'class') e.className = v;
            else if (k === 'text') e.textContent = v;
            else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
            else e.setAttribute(k, v);
        }
        kids.forEach((k) => k != null && e.append(k));
        return e;
    }

    function icon(name) {
        const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        const u = document.createElementNS('http://www.w3.org/2000/svg', 'use');
        u.setAttribute('href', '#i-' + name);
        s.append(u);
        return s;
    }

    function seconds(s) { return (Math.round((s || 0) * 10) / 10) + ' s'; }
    function when(t) {
        return t ? new Date(t * 1000).toLocaleString([], { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }) : '';
    }

    // ---- window, navigation, dialogs, toasts -------------------------------

    function dark() {
        const bs = document.documentElement.getAttribute('data-bs-theme');
        return bs ? bs === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
    }
    root.classList.toggle('w-dark', dark());

    function go(page) {
        root.querySelectorAll('.w-page').forEach((p) => { p.hidden = p.dataset.page !== page; });
        root.querySelectorAll('.w-navitem').forEach((b) => {
            if (b.dataset.page === page) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current');
        });
        try { localStorage.setItem('shoutouts-page', page); } catch (e) { /* private mode */ }
        if (page === 'faces' || page === 'home') drawFace();
    }
    root.querySelectorAll('.w-navitem').forEach((b) => b.addEventListener('click', () => {
        go(b.dataset.page);
        if (win.clientWidth < 700) win.classList.add('w-compact');
    }));
    let navChosen = false;
    $('w-hamburger').addEventListener('click', () => { navChosen = true; win.classList.toggle('w-compact'); });
    const fitNav = () => { if (!navChosen) win.classList.toggle('w-compact', win.clientWidth < 1000); };
    window.addEventListener('resize', fitNav);
    fitNav();

    $('w-min').addEventListener('click', () => win.classList.toggle('w-min'));
    $('w-max').addEventListener('click', () => {
        const max = win.classList.toggle('w-max');
        win.classList.remove('w-min');
        $('w-max').title = max ? 'Restore Down' : 'Maximize';
        $('w-max').querySelector('use').setAttribute('href', max ? '#i-restore' : '#i-max');
        document.body.style.overflow = max ? 'hidden' : '';
    });
    $('w-close').addEventListener('click', async () => {
        if (await ask('Close Shout Outs?', "Shout-outs keep playing between songs; this only closes the page.", 'Close')) {
            window.location.href = 'index.php';
        }
    });
    document.querySelector('#shoutouts .w-titlebar').addEventListener('dblclick', (e) => {
        if (!e.target.closest('button')) $('w-max').click();
    });

    // A Windows content dialog. Resolves true for the primary button.
    function ask(title, text, primary, secondary) {
        return new Promise((resolve) => {
            const done = (v) => { smoke.remove(); document.removeEventListener('keydown', key); resolve(v); };
            const key = (e) => { if (e.key === 'Escape') done(false); };
            const ok = el('button', { type: 'button', class: 'w-btn w-accent', text: primary, onclick: () => done(true) });
            const buttons = [ok];
            if (secondary !== null) buttons.push(el('button', { type: 'button', class: 'w-btn', text: secondary || 'Cancel', onclick: () => done(false) }));
            const smoke = el('div', { class: 'w-smoke' },
                el('div', { class: 'w-dialog', role: 'dialog' }, el('h3', { text: title }), el('p', { text }), el('div', { class: 'w-row' }, ...buttons)));
            root.append(smoke);
            document.addEventListener('keydown', key);
            ok.focus();
        });
    }
    function tell(title, text) { return ask(title, text, 'OK', null); }

    // An Action Center style toast, bottom right.
    function toast(text, bad) {
        const t = el('div', { class: 'w-toast' + (bad ? ' w-bad' : '') },
            el('div', { class: 'w-toasthead' }, icon(bad ? 'warn' : 'app'), 'Shout Outs'),
            el('div', { class: 'w-toastbody', text }));
        $('w-toasts').append(t);
        setTimeout(() => t.remove(), bad ? 9000 : 4500);
        t.addEventListener('click', () => t.remove());
    }

    // ---- status ----------------------------------------------------------

    async function refresh() {
        try {
            const r = await fetch(API + '/status', { cache: 'no-store' });
            const a = await r.json();
            if (!a.ok) throw new Error(a.message || 'no answer');
            const first = !state;
            state = a;
            if (first || !savePending) { cfg = a.config; if (first) fillSettings(); }
            drawStatus();
            drawQueue();
        } catch (e) {
            $('so-state').textContent = "Can't reach the plugin: " + e.message;
        }
    }

    function drawStatus() {
        const st = state.status || {};
        const p = st.player || {};
        const q = state.queue;
        const playing = q.find((i) => i.state === 'playing');
        const next = q.filter((i) => i.state === 'next');
        let text, dot;
        if (playing) { text = 'Playing: ' + playing.text; dot = 'playing'; }
        else if (next.length) { text = 'Up after this song: ' + next.map((i) => i.text).join(' / '); dot = 'next'; }
        else if (!cfg.armed) { text = 'Off: shout-outs only play when you press Play now.'; dot = 'held'; }
        else if (!p.status || p.status === 'idle') { text = 'On, waiting for the show to start.'; dot = 'queued'; }
        else { text = q.some((i) => i.state === 'queued' && !i.hold) ? 'On, waiting for the next gap between songs.' : 'On: add a shout-out and it plays after the current song.'; dot = 'queued'; }
        $('so-state').textContent = text;
        $('so-status').dataset.state = dot;
        $('so-armed').checked = !!cfg.armed;
        $('so-armed').nextElementSibling.textContent = cfg.armed ? 'On' : 'Off';
        const warn = [];
        if (!state.running) warn.push("The plugin's background program isn't running. Restart FPPD (the button at the bottom of FPP's pages).");
        else if (st.fpp === false) warn.push("The plugin can't reach FPP's own API.");
        if (!state.hasKey) warn.push('Add your ElevenLabs API key under Voice.');
        if (!cfg.faces.length) warn.push('Add a singing face under Singing faces.');
        $('so-warn').hidden = !warn.length;
        $('so-warntext').textContent = warn.join(' ');
        $('so-log').textContent = (st.log || []).slice().reverse().join('\n');
        drawTelegram();
        drawWriteState();
        const waiting = q.filter((i) => i.state !== 'played').length;
        $('w-qbadge').textContent = waiting ? String(waiting) : '';
    }

    function drawAiKey() {
        $('so-aikeystate').textContent = state.hasAiKey ? 'A key is saved. It stays on this player and is never shown again.'
            : 'Make one at platform.claude.com (Settings, API keys). Saving checks it with Anthropic.';
        $('so-aidelete').disabled = !state.hasAiKey;
    }
    $('so-aisave').addEventListener('click', async () => {
        const key = $('so-aikey').value.trim();
        if (!key) { $('so-aikey').focus(); return; }
        $('so-aikeystate').textContent = 'Checking the key with Anthropic…';
        try {
            await call('aiSaveKey', { key });
            $('so-aikey').value = '';
            state.hasAiKey = true;
            toast('Claude API key saved. Try "Write it for me" on Home.');
        } catch (e) { $('so-aikeystate').textContent = e.message; return; }
        drawAiKey();
        drawWriteState();
    });
    $('so-aidelete').addEventListener('click', async () => {
        if (!await ask('Remove the Claude API key?', 'Claude stops writing shout-outs until you add a key again. Everything else keeps working.', 'Remove')) return;
        try { await call('aiDeleteKey'); state.hasAiKey = false; } catch (e) { tell("Couldn't remove it", e.message); }
        drawAiKey();
        drawWriteState();
    });

    let tgChatCount = null;
    function drawTelegram() {
        const t = state.telegram || {};
        const box = $('so-tgstatus');
        if (!t.hasToken) { $('so-tgstate').textContent = 'No bot yet. Make one with @BotFather and paste its token below.'; box.dataset.state = 'held'; }
        else if (t.error) { $('so-tgstate').textContent = t.error; box.dataset.state = 'next'; }
        else if (!state.running) { $('so-tgstate').textContent = "Saved, but the background program isn't running."; box.dataset.state = 'next'; }
        else if (t.bot) { $('so-tgstate').textContent = 'Listening as @' + t.bot + (t.botName ? ' (' + t.botName + ')' : '') + '.'; box.dataset.state = 'playing'; }
        else { $('so-tgstate').textContent = 'Connecting…'; box.dataset.state = 'queued'; }
        $('so-tgdelete').disabled = !t.hasToken;
        $('so-tgpair').disabled = !t.hasToken;
        const pairing = t.pair && t.bot;
        $('so-tgpairbox').hidden = !pairing;
        if (pairing) {
            $('so-tgcode').textContent = t.pair;
            $('so-tgcode2').textContent = t.pair;
            $('so-tglink').textContent = '@' + t.bot;
            $('so-tglink').href = 'https://t.me/' + encodeURIComponent(t.bot);
        }
        const chats = cfg.tgChats || [];
        if (tgChatCount !== null && chats.length > tgChatCount) toast('Paired with ' + chats[chats.length - 1].name + '.');
        tgChatCount = chats.length;
        const body = $('so-tgchats');
        const shown = JSON.stringify(chats);
        if (body.dataset.shown === shown) return;
        body.dataset.shown = shown;
        body.replaceChildren(...chats.map((c) => el('tr', {},
            el('td', { text: c.name }),
            el('td', { style: 'text-align:right' }, iconBtn('delete', 'Unpair this chat', async () => {
                if (!await ask('Unpair ' + c.name + '?', "That chat won't be able to send shout-outs any more. You can pair it again later.", 'Unpair')) return;
                save({ tgChats: cfg.tgChats.filter((x) => x.id !== c.id) }, pageOf(body));
            })))));
        $('so-tgnochats').hidden = chats.length > 0;
    }

    $('so-tgsave').addEventListener('click', async () => {
        const token = $('so-tgtoken').value.trim();
        if (!token) { $('so-tgtoken').focus(); return; }
        $('so-tgtokenmsg').textContent = 'Checking the token with Telegram…';
        try {
            const a = await call('tgSaveToken', { token });
            $('so-tgtoken').value = '';
            $('so-tgtokenmsg').textContent = '';
            toast('Bot saved: @' + a.bot + '. Now pair your chat.');
        } catch (e) { $('so-tgtokenmsg').textContent = e.message; }
        refresh();
    });
    $('so-tgdelete').addEventListener('click', async () => {
        if (!await ask('Remove the bot?', 'The bot stops taking shout-outs. Paired chats are kept, in case you add it back.', 'Remove')) return;
        try { await call('tgDeleteToken'); } catch (e) { tell("Couldn't remove it", e.message); }
        refresh();
    });
    $('so-tgpair').addEventListener('click', async () => {
        try { await call('tgPair'); } catch (e) { tell("Couldn't make a code", e.message); }
        refresh();
    });

    function drawQueue() {
        const list = $('so-queue');
        list.replaceChildren();
        state.queue.forEach((it, i) => {
            const label = { queued: it.hold ? 'Held' : 'Queued', next: 'Plays after this song', playing: 'Playing now', failed: 'Problem: ' + (it.error || '') }[it.state] || it.state;
            const busy = it.state === 'playing' || it.state === 'next';
            list.append(el('li', { class: 'w-item', 'data-state': it.state, 'data-hold': String(!!it.hold) },
                el('div', { class: 'w-text' },
                    el('div', { class: 'w-words', text: it.text }),
                    el('div', { class: 'w-sub', text: [label, it.voiceName, seconds(it.seconds), it.takes > 1 ? 'take ' + it.takes : '', it.spoken ? 'says: ' + it.spoken : ''].filter(Boolean).join('  ·  ') })),
                el('div', { class: 'w-actions' },
                    iconBtn('play', 'Listen and watch the face', () => preview(it.id)),
                    iconBtn('redo', 'Redo voice: a new take with the current voice settings and pronunciations (uses ElevenLabs characters)', () => redo(it.id), busy),
                    textBtn('Play now', 'Pause the song, play this, then carry on', () => act('playNow', it.id), busy),
                    textBtn(it.hold ? 'Release' : 'Hold', it.hold ? 'Let it play at the next break' : "Keep it, but don't play it yet", () => act('hold', it.id, { hold: !it.hold }), busy),
                    iconBtn('up', 'Earlier', () => act('move', it.id, { dir: 'up' }), busy || i === 0),
                    iconBtn('down', 'Later', () => act('move', it.id, { dir: 'down' }), busy || i === state.queue.length - 1),
                    iconBtn('delete', 'Remove', () => act('remove', it.id), it.state === 'playing'))));
        });
        $('so-qempty').hidden = state.queue.length > 0;
        $('so-qcount').textContent = state.queue.length ? '(' + state.queue.length + ')' : '';
        const hist = $('so-history');
        hist.replaceChildren();
        state.history.forEach((it) => hist.append(el('li', { class: 'w-item' },
            el('div', { class: 'w-text' },
                el('div', { class: 'w-words', text: it.text }),
                el('div', { class: 'w-sub', text: ['Played ' + when(it.played), it.voiceName, seconds(it.seconds)].filter(Boolean).join('  ·  ') })),
            el('div', { class: 'w-actions' },
                iconBtn('play', 'Listen', () => preview(it.id)),
                textBtn('Queue again', 'Play it again at a coming break', () => act('again', it.id)),
                iconBtn('delete', 'Delete', () => act('remove', it.id))))));
        $('so-hempty').hidden = state.history.length > 0;
        $('so-clearhist').disabled = !state.history.length;
    }

    function iconBtn(name, title, fn, disabled) {
        const b = el('button', { type: 'button', class: 'w-btn w-icon', title, 'aria-label': title, onclick: fn }, icon(name));
        b.disabled = !!disabled;
        return b;
    }
    function textBtn(text, title, fn, disabled) {
        const b = el('button', { type: 'button', class: 'w-btn w-small', title, text, onclick: fn });
        b.disabled = !!disabled;
        return b;
    }

    async function redo(id) {
        toast('Making a new take\u2026');
        try {
            await call('redo', { id });
            toast('New take ready. Press \u25B6 to hear it.');
            loadUsage();
        } catch (e) { tell("Couldn't redo it", e.message); }
        refresh();
    }

    // Pronunciations
    function drawPronunciations() {
        const body = $('so-pronlist');
        const rules = cfg.pronounce || [];
        const shown = JSON.stringify(rules);
        if (body.dataset.shown === shown) return;
        body.dataset.shown = shown;
        body.replaceChildren(...rules.map((r, i) => el('tr', {},
            el('td', { text: r.word }), el('td', { text: r.say }),
            el('td', { style: 'text-align:right' }, iconBtn('delete', 'Remove this pronunciation', () => {
                const list = cfg.pronounce.slice();
                list.splice(i, 1);
                save({ pronounce: list }, pageOf(body));
                drawPronunciations();
            })))));
        $('so-pronempty').hidden = rules.length > 0;
    }
    $('so-pronadd').addEventListener('click', () => {
        const word = $('so-pronword').value.trim();
        const say = $('so-pronsay').value.trim();
        if (!word) { $('so-pronword').focus(); return; }
        if (!say) { $('so-pronsay').focus(); return; }
        const list = (cfg.pronounce || []).filter((r) => r.word.toLowerCase() !== word.toLowerCase());
        list.push({ word, say });
        save({ pronounce: list }, pageOf($('so-pronadd')));
        $('so-pronword').value = $('so-pronsay').value = '';
        drawPronunciations();
        $('so-pronword').focus();
    });
    $('so-pronsay').addEventListener('keydown', (e) => { if (e.key === 'Enter') $('so-pronadd').click(); });

    async function act(verb, id, extra) {
        try {
            await call(verb, Object.assign({ id }, extra || {}));
            if (verb === 'playNow') toast('Playing it now. The song carries on afterwards.');
            if (verb === 'again') toast('Queued again.');
        } catch (e) { tell("That didn't work", e.message); }
        refresh();
    }

    // ---- new shout-outs --------------------------------------------------

    $('so-text').addEventListener('input', () => { $('so-count').textContent = $('so-text').value.length + ' / 1000'; });
    root.querySelectorAll('.w-chip').forEach((c) => c.addEventListener('click', () => {
        const t = $('so-text');
        t.value = c.dataset.text + t.value.replace(/^(Merry Christmas to |Happy birthday, |Welcome to the show, |A big shout-out to )/, '');
        t.focus();
        t.setSelectionRange(t.value.length, t.value.length);
        t.dispatchEvent(new Event('input'));
    }));

    async function add(hold) {
        const text = $('so-text').value.trim();
        if (!text) { $('so-text').focus(); return; }
        const sel = $('so-voice-once');
        const msg = $('so-addmsg');
        $('so-add').disabled = $('so-addhold').disabled = true;
        $('so-busy').hidden = false;
        msg.className = 'w-sub';
        msg.textContent = 'Making the voice…';
        try {
            await call('create', { text, hold, voiceId: sel.value, voiceName: sel.selectedOptions[0] ? sel.selectedOptions[0].dataset.name : '' });
            $('so-text').value = '';
            $('so-text').dispatchEvent(new Event('input'));
            msg.textContent = '';
            toast(hold ? 'Added and held. Press Release when it should play.' : 'Added to the queue.');
            $('so-writtennote').hidden = true;
            exactDraft = '';
            loadUsage();
        } catch (e) {
            msg.className = 'w-error';
            msg.textContent = e.message;
        }
        $('so-busy').hidden = true;
        $('so-add').disabled = $('so-addhold').disabled = false;
        refresh();
    }
    $('so-add').addEventListener('click', () => add(false));
    $('so-addhold').addEventListener('click', () => add(true));

    // "Write it for me": Claude turns an instruction into the words to say.
    let mode = 'exact';
    let written = null;          // {instruction, text} of the last thing Claude wrote
    let exactDraft = '';         // what was in the box before switching to "write"
    let writeDraft = '';
    function setMode(m) {
        if (m === mode) return;
        const t = $('so-text');
        if (mode === 'exact') exactDraft = t.value; else writeDraft = t.value;
        mode = m;
        t.value = m === 'exact' ? exactDraft : writeDraft;
        t.placeholder = m === 'exact' ? 'Merry Christmas to the Johnson family, all the way from Ohio!'
            : 'Welcome the Johnson family to the light show and thank them for coming';
        $('so-mode-exact').setAttribute('aria-selected', String(m === 'exact'));
        $('so-mode-write').setAttribute('aria-selected', String(m === 'write'));
        ['so-add', 'so-addhold'].forEach((id) => { $(id).hidden = m !== 'exact'; });
        ['so-write', 'so-writequeue'].forEach((id) => { $(id).hidden = m !== 'write'; });
        $('so-chips').style.visibility = m === 'exact' ? '' : 'hidden';
        if (m === 'write') $('so-writtennote').hidden = true;
        drawWriteState();
        t.dispatchEvent(new Event('input'));
        t.focus();
    }
    function drawWriteState() {
        const noKey = mode === 'write' && state && !state.hasAiKey;
        $('so-nokey').hidden = !noKey;
        $('so-write').disabled = $('so-writequeue').disabled = !!noKey;
    }
    $('so-mode-exact').addEventListener('click', () => setMode('exact'));
    $('so-mode-write').addEventListener('click', () => setMode('write'));
    $('so-gotoai').addEventListener('click', () => go('ai'));

    async function writeIt(queueToo, again) {
        const instruction = again ? written.instruction : $('so-text').value.trim();
        if (!instruction) { $('so-text').focus(); return; }
        const msg = $('so-addmsg');
        const buttons = ['so-add', 'so-addhold', 'so-write', 'so-writequeue', 'so-another'];
        buttons.forEach((id) => { $(id).disabled = true; });
        $('so-busy').hidden = false;
        msg.className = 'w-sub';
        msg.textContent = again ? 'Writing another…' : 'Claude is writing it…';
        try {
            const a = await call('aiWrite', { instruction, previous: again ? $('so-text').value : undefined });
            written = { instruction, text: a.text };
            writeDraft = '';
            if (queueToo) {
                msg.textContent = 'Making the voice…';
                const sel = $('so-voice-once');
                await call('create', { text: a.text, voiceId: sel.value, voiceName: sel.selectedOptions[0] ? sel.selectedOptions[0].dataset.name : '' });
                $('so-text').value = '';
                $('so-text').dispatchEvent(new Event('input'));
                toast('Claude wrote it and it\u2019s queued: \u201c' + a.text + '\u201d');
                loadUsage();
            } else {
                exactDraft = a.text;
                if (mode !== 'exact') setMode('exact'); else { $('so-text').value = a.text; $('so-text').dispatchEvent(new Event('input')); }
                $('so-writtenfrom').textContent = 'Written by Claude from \u201c' + instruction + '\u201d. Edit it if you like, then Add to queue.';
                $('so-writtennote').hidden = false;
            }
            msg.textContent = '';
        } catch (e) {
            msg.className = 'w-error';
            msg.textContent = e.message;
        }
        $('so-busy').hidden = true;
        buttons.forEach((id) => { $(id).disabled = false; });
        drawWriteState();
        refresh();
    }
    $('so-write').addEventListener('click', () => writeIt(false));
    $('so-writequeue').addEventListener('click', () => writeIt(true));
    $('so-another').addEventListener('click', () => { if (written) writeIt(false, true); });
    $('so-text').addEventListener('input', () => {
        if (mode === 'exact' && written && $('so-text').value.trim() === '') $('so-writtennote').hidden = true;
    });
    $('so-text').addEventListener('keydown', (e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { if (mode === 'write') writeIt(false); else add(false); } });
    $('so-clearhist').addEventListener('click', async () => {
        if (await ask('Delete every played shout-out?', "Their audio is deleted too. This can't be undone.", 'Delete')) act('clearHistory');
    });

    // ---- settings --------------------------------------------------------

    let saveTimer = null;
    let savePending = null;
    function save(part, box) {
        Object.assign(cfg, part);
        savePending = Object.assign(savePending || {}, part);
        clearTimeout(saveTimer);
        saveTimer = setTimeout(async () => {
            const send = savePending;
            savePending = null;
            try {
                const a = await call('saveConfig', { config: send });
                cfg = a.config;
                const s = box && box.querySelector('.w-saved');
                if (s) { s.classList.add('show'); setTimeout(() => s.classList.remove('show'), 1500); }
            } catch (e) { tell("Couldn't save that", e.message); }
            drawFaces();
            drawStatus();
        }, 400);
    }
    const pageOf = (e) => e.closest('.w-page');

    function fill(input) {
        if (input.type !== 'range') return;
        const pct = (input.value - input.min) / (input.max - input.min) * 100;
        input.style.setProperty('--fill', pct + '%');
    }

    function fillSettings() {
        root.querySelectorAll('[data-key]').forEach((input) => {
            const k = input.dataset.key;
            if (input.type === 'checkbox') input.checked = !!cfg[k];
            else if (input.tagName !== 'SELECT') input.value = cfg[k];
            fill(input);
            showValue(k);
            if (input.dataset.bound) return;
            input.dataset.bound = 1;
            input.addEventListener(input.type === 'range' ? 'input' : 'change', () => {
                let v = input.type === 'checkbox' ? input.checked : input.value;
                if (input.type === 'number' || input.type === 'range') v = Number(v);
                fill(input);
                showValue(k, v);
                save({ [k]: v }, pageOf(input));
                if (k === 'blink' || k === 'brightness') drawFace();
            });
        });
        root.querySelectorAll('[data-color]').forEach((input) => {
            input.value = cfg.colors[input.dataset.color];
            input.oninput = () => { save({ colors: Object.assign({}, cfg.colors, { [input.dataset.color]: input.value }) }, pageOf(input)); drawFace(); };
        });
        root.querySelectorAll('input[name=so-rest]').forEach((r) => {
            r.checked = r.value === cfg.restOfShow;
            r.onchange = () => save({ restOfShow: r.value }, pageOf(r));
        });
        root.querySelectorAll('input[name=so-tgplain]').forEach((r) => {
            r.checked = r.value === cfg.tgPlain;
            r.onchange = () => save({ tgPlain: r.value }, pageOf(r));
        });
        $('so-aimodel').replaceChildren(...(state.aiModels || []).map((m) => el('option', { value: m.id, text: m.name })));
        $('so-aimodel').value = cfg.aiModel;
        drawAiKey();
        drawPronunciations();
        $('so-glowcolor').value = cfg.glowColor;
        $('so-glowcolor').oninput = () => save({ glowColor: $('so-glowcolor').value }, pageOf($('so-glowcolor')));
        drawFaces();
        loadFpp();
        if (state.hasKey) { loadVoices(); loadModels(); loadUsage(); }
        drawKey();
    }

    function showValue(k, v) {
        root.querySelectorAll('[data-show="' + k + '"]').forEach((span) => {
            const x = v === undefined ? cfg[k] : v;
            span.textContent = k === 'levelDb' ? x + ' dB' : k === 'syncMs' ? (x > 0 ? '+' : '') + x + ' ms'
                : k === 'brightness' ? x + '%' : k === 'speed' ? Number(x).toFixed(2) + '×'
                : ['stability', 'similarity', 'style'].includes(k) ? Math.round(x * 100) + '%' : x;
        });
    }

    $('so-armed').addEventListener('change', () => {
        $('so-armed').nextElementSibling.textContent = $('so-armed').checked ? 'On' : 'Off';
        save({ armed: $('so-armed').checked });
    });

    // ElevenLabs key, voices, models, usage
    function drawKey() {
        $('so-keystate').textContent = state.hasKey ? 'A key is saved. It stays on this player and is never shown again.'
            : 'From elevenlabs.io: your profile, API Keys. It needs Text to Speech, Voices (read), Models and User (read).';
    }
    $('so-savekey').addEventListener('click', async () => {
        const key = $('so-key').value.trim();
        if (!key) { $('so-key').focus(); return; }
        $('so-keystate').textContent = 'Checking the key with ElevenLabs…';
        try {
            await call('saveKey', { key });
            $('so-key').value = '';
            state.hasKey = true;
            drawKey();
            toast('ElevenLabs key saved.');
            loadVoices(); loadModels(); loadUsage();
        } catch (e) { $('so-keystate').textContent = e.message; }
    });
    $('so-delkey').addEventListener('click', async () => {
        if (!await ask('Remove the ElevenLabs key?', 'New shout-outs can\'t be made until you add a key again. Queued ones still play.', 'Remove')) return;
        await call('deleteKey');
        state.hasKey = false;
        drawKey();
    });

    async function loadVoices() {
        try {
            voices = (await call('voices')).voices;
        } catch (e) { $('so-usage').textContent = e.message; return; }
        voices.sort((a, b) => a.name.localeCompare(b.name));
        for (const sel of [$('so-voice'), $('so-voice-once')]) {
            sel.replaceChildren();
            if (sel.id === 'so-voice-once') sel.append(el('option', { value: '', text: 'Default voice' + (cfg.voiceName ? ' (' + cfg.voiceName + ')' : '') }));
            else if (!cfg.voiceId) sel.append(el('option', { value: '', text: 'Pick a voice' }));
            voices.forEach((v) => {
                const o = el('option', { value: v.id, text: v.name + (v.about ? ' — ' + v.about : '') });
                o.dataset.name = v.name;
                sel.append(o);
            });
        }
        $('so-voice').value = cfg.voiceId;
        $('so-voice').onchange = () => {
            const v = voices.find((x) => x.id === $('so-voice').value);
            save({ voiceId: v ? v.id : '', voiceName: v ? v.name : '' }, pageOf($('so-voice')));
            $('so-voice-once').options[0].textContent = 'Default voice' + (v ? ' (' + v.name + ')' : '');
        };
    }
    $('so-voicesample').addEventListener('click', async () => {
        const v = voices.find((x) => x.id === $('so-voice').value);
        if (!v || !v.preview) { toast('ElevenLabs has no sample for this voice.'); return; }
        unlockAudio();
        playingPreview = null;
        try { await playSound(API + '/audio?voice=' + encodeURIComponent(v.id)); }
        catch (e) { tell("Couldn't play the sample", e.message); }
    });

    async function loadModels() {
        try {
            const models = (await call('models')).models;
            const sel = $('so-model');
            sel.replaceChildren();
            if (!models.some((m) => m.id === cfg.modelId)) models.unshift({ id: cfg.modelId, name: cfg.modelId });
            const rank = (m) => (m.id === 'eleven_v4' ? 0 : 1);
            models.sort((a, b) => rank(a) - rank(b));
            models.forEach((m) => sel.append(el('option', { value: m.id, text: (m.name || m.id) + (m.id === 'eleven_v4' ? ' (recommended)' : '') })));
            sel.value = cfg.modelId;
            sel.onchange = () => save({ modelId: sel.value }, pageOf(sel));
        } catch (e) { /* the voices call reports problems */ }
    }

    async function loadUsage() {
        try {
            const u = (await call('usage')).usage;
            if (u && u.limit) {
                const reset = u.resets ? ', resets ' + new Date(u.resets * 1000).toLocaleDateString() : '';
                $('so-usage').textContent = u.used.toLocaleString() + ' of ' + u.limit.toLocaleString() + ' characters used this period' + reset + '.';
            }
        } catch (e) { $('so-usage').textContent = e.message; }
    }

    // FPP models and playlists
    async function loadFpp() {
        try {
            fppModels = (await (await fetch('api/models', { cache: 'no-store' })).json()).map((m) => m.Name).sort();
        } catch (e) { fppModels = []; }
        let playlists = [];
        try {
            playlists = (await (await fetch('api/playlists', { cache: 'no-store' })).json()).filter((p) => p !== state.playlist);
        } catch (e) { /* none */ }
        checks($('so-playlists'), playlists, 'playlists');
        const faceModels = cfg.faces.map((f) => f.model);
        checks($('so-glow'), fppModels.filter((m) => !faceModels.includes(m)), 'glowModels');
        fillFppSelect();
        drawFaces();
    }

    function checks(box, names, key) {
        box.replaceChildren();
        names.forEach((n) => {
            const c = el('input', { type: 'checkbox' });
            c.checked = cfg[key].includes(n);
            c.addEventListener('change', () => {
                const set = new Set(cfg[key]);
                c.checked ? set.add(n) : set.delete(n);
                save({ [key]: [...set] }, pageOf(box));
            });
            box.append(el('label', { class: 'w-check' }, c, n));
        });
        if (!names.length) box.append(el('span', { class: 'w-sub', text: 'None found on this player.' }));
    }

    // Faces
    function drawFaces() {
        const body = $('so-facelist');
        body.replaceChildren();
        cfg.faces.forEach((f, i) => body.append(el('tr', {},
            el('td', { text: f.model + (fppModels.length && !fppModels.includes(f.model) ? '  (not in FPP!)' : '') }),
            el('td', { class: 'w-sub', text: (f.xlModel || '') + ' / ' + (f.faceName || '') }),
            el('td', { style: 'text-align:right' }, iconBtn('delete', 'Stop using this face', async () => {
                if (!await ask('Remove ' + f.model + '?', "It won't talk in shout-outs any more. You can add it again from your xLights layout.", 'Remove')) return;
                const faces = cfg.faces.slice();
                faces.splice(i, 1);
                save({ faces }, pageOf(body));
            })))));
        $('so-nofaces').hidden = cfg.faces.length > 0;
        drawFace();
    }

    $('so-xml').addEventListener('change', async () => {
        const file = $('so-xml').files[0];
        if (!file) return;
        $('so-xmlname').textContent = 'Reading ' + file.name + '…';
        const doc = new DOMParser().parseFromString(await file.text(), 'text/xml');
        xmlModels = [];
        doc.querySelectorAll('model').forEach((m) => {
            const faces = [...m.querySelectorAll(':scope > faceInfo')].filter((f) => f.getAttribute('Type') === 'NodeRange'
                && [...f.attributes].some((a) => a.name.startsWith('Mouth-') && /\d/.test(a.value)));
            if (!faces.length) return;
            xmlModels.push({ name: m.getAttribute('name'), layout: layoutOf(m),
                faces: faces.map((f) => ({ name: f.getAttribute('Name'), parts: Object.fromEntries([...f.attributes].map((a) => [a.name, a.value])) })) });
        });
        if (!xmlModels.length) {
            $('so-xmlname').textContent = 'No models with a node-range face definition in ' + file.name + '.';
            $('so-importrow').hidden = true;
            return;
        }
        $('so-xmlname').textContent = file.name + ': ' + xmlModels.length + ' model(s) with faces.';
        const sel = $('so-xlmodel');
        sel.replaceChildren(...xmlModels.map((m, i) => el('option', { value: i, text: m.name })));
        sel.onchange = pickXmlModel;
        $('so-importrow').hidden = false;
        pickXmlModel();
    });

    function pickXmlModel() {
        const m = xmlModels[$('so-xlmodel').value];
        $('so-xlface').replaceChildren(...m.faces.map((f, i) => el('option', { value: i, text: f.name })));
        fillFppSelect();
    }

    function fillFppSelect() {
        const sel = $('so-fppmodel');
        const m = xmlModels[$('so-xlmodel').value];
        sel.replaceChildren(...fppModels.map((n) => el('option', { value: n, text: n })));
        if (m) {
            const want = m.name.replace(/[^A-Za-z0-9]+/g, '_').toLowerCase();
            const hit = fppModels.find((n) => n.replace(/[^A-Za-z0-9]+/g, '_').toLowerCase() === want);
            if (hit) sel.value = hit;
        }
    }

    $('so-addface').addEventListener('click', () => {
        const m = xmlModels[$('so-xlmodel').value];
        const f = m.faces[$('so-xlface').value];
        const model = $('so-fppmodel').value;
        if (!model) { tell('No FPP models', 'Upload your layout from xLights with FPP Connect first.'); return; }
        const faces = cfg.faces.filter((x) => x.model !== model);
        faces.push({ model, xlModel: m.name, faceName: f.name, parts: f.parts, layout: m.layout });
        save({ faces }, pageOf($('so-addface')));
        toast(model + ' added.');
        loadFpp();
    });

    // Where each node sits, from a custom model's grid (for the preview only).
    function layoutOf(m) {
        const w = Number(m.getAttribute('CustomWidth') || m.getAttribute('parm1') || 0);
        const h = Number(m.getAttribute('CustomHeight') || m.getAttribute('parm2') || 0);
        const nodes = [];
        const comp = m.getAttribute('CustomModelCompressed');
        const grid = m.getAttribute('CustomModel');
        if (comp) {
            comp.split(';').forEach((t) => {
                const p = t.split(',').map(Number);
                if (p.length >= 3 && p.every((x) => !isNaN(x))) nodes.push([p[0], p[p.length - 1], p[p.length - 2]]);
            });
        } else if (grid) {
            grid.split('|')[0].split(';').forEach((row, y) => row.split(',').forEach((v, x) => {
                if (v.trim() && !isNaN(Number(v))) nodes.push([Number(v), x, y]);
            }));
        }
        if (!nodes.length) return null;
        return { w: w || Math.max(...nodes.map((n) => n[1])) + 1, h: h || Math.max(...nodes.map((n) => n[2])) + 1, nodes };
    }

    function nodeSet(spec) {
        const out = new Set();
        String(spec || '').split(',').forEach((p) => {
            p = p.trim();
            if (!p) return;
            const [a, b] = p.split('-').map(Number);
            if (isNaN(a)) return;
            for (let n = Math.min(a, b || a); n <= Math.max(a, b || a); n++) out.add(n);
        });
        return out;
    }

    function partNodes(face, names) {
        const s = new Set();
        names.forEach((n) => nodeSet(face.parts[n]).forEach((x) => s.add(x)));
        return s;
    }

    function scaleColour(hex, k) {
        const n = parseInt(hex.slice(1), 16);
        const c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => Math.round(v * k));
        return 'rgb(' + c.join(',') + ')';
    }

    function drawFace(mouth, eyesClosed) {
        if (!cfg) return;
        root.querySelectorAll('canvas.so-canvas').forEach((c) => {
            const g = c.getContext('2d');
            g.fillStyle = '#000';
            g.fillRect(0, 0, c.width, c.height);
            const face = cfg.faces.find((f) => f.layout);
            if (!face) {
                g.fillStyle = '#888';
                g.font = '15px "Segoe UI", system-ui, sans-serif';
                g.fillText(cfg.faces.length ? 'No layout to draw' : 'No singing face yet', 16, 28);
                if (mouth !== undefined) { g.fillStyle = '#fff'; g.font = '40px "Segoe UI", system-ui, sans-serif'; g.fillText(PHONEMES[mouth], 16, 120); }
                return;
            }
            const m = mouth === undefined ? PHONEMES.indexOf('rest') : mouth;
            const L = face.layout;
            const scale = Math.min((c.width - 20) / L.w, (c.height - 20) / L.h);
            const k = 0.35 + 0.65 * (cfg.brightness / 100);
            const colour = {};
            const paint = (set, col) => set.forEach((n) => { colour[n] = scaleColour(col, k); });
            paint(partNodes(face, ['FaceOutline']), cfg.colors.outline);
            paint(partNodes(face, ['FaceOutline2']), cfg.colors.outline2);
            const closed = partNodes(face, ['Eyes-Closed', 'Eyes-Closed2', 'Eyes-Closed3']);
            paint(eyesClosed && closed.size ? closed : partNodes(face, ['Eyes-Open', 'Eyes-Open2', 'Eyes-Open3']), cfg.colors.eyes);
            paint(partNodes(face, ['Mouth-' + PHONEMES[m], 'Mouth-' + PHONEMES[m] + '2']), cfg.colors.mouth);
            const r = Math.max(1.5, scale * 1.2);
            const ox = (c.width - L.w * scale) / 2;
            const oy = (c.height - L.h * scale) / 2;
            L.nodes.forEach(([n, x, y]) => {
                g.fillStyle = colour[n] || '#1a1a1a';
                g.beginPath();
                g.arc(ox + x * scale, oy + y * scale, r, 0, 7);
                g.fill();
            });
        });
    }

    // Sound goes through Web Audio rather than an <audio> element: FPP's web
    // server doesn't answer the byte-range requests Safari insists on for
    // media ("The operation is not supported"), and FPP's security policy
    // blocks blob: media URLs. A fetched, decoded buffer needs neither.
    let audioCtx = null;
    let sound = null;            // {source, t0, duration}

    // Called first thing in a click, before any await: Safari only lets a
    // page start sound from inside the user's tap.
    function unlockAudio() {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return;
        if (!audioCtx) audioCtx = new AC();
        if (audioCtx.state === 'suspended') audioCtx.resume();
    }

    function stopSound() {
        if (sound) { try { sound.source.stop(); } catch (e) { /* already ended */ } sound = null; }
    }

    async function playSound(url) {
        if (!audioCtx) throw new Error("This browser can't play sound from a web page.");
        const r = await fetch(url, { cache: 'no-store' });
        if (!r.ok) {
            let m = 'The player answered ' + r.status;
            try { m = (await r.json()).message || m; } catch (e) { /* not JSON */ }
            throw new Error(m);
        }
        const data = await r.arrayBuffer();
        const buffer = await new Promise((ok, bad) => {
            const p = audioCtx.decodeAudioData(data, ok, () => bad(new Error("The browser couldn't read the audio.")));
            if (p && p.catch) p.catch(() => {});
        });
        stopSound();
        const source = audioCtx.createBufferSource();
        source.buffer = buffer;
        source.connect(audioCtx.destination);
        const t0 = audioCtx.currentTime + 0.05;
        source.start(t0);
        sound = { source, t0, duration: buffer.duration };
        source.onended = () => { if (sound && sound.source === source) sound = null; };
        return sound;
    }

    // Listen to a shout-out and watch the first face mouth it.
    async function preview(id) {
        unlockAudio();
        try {
            const p = await call('preview', { id });
            p.blinkSet = new Set(p.blinks);
            playingPreview = null;
            await playSound(API + '/audio?id=' + encodeURIComponent(id) + '&t=' + Date.now());
            playingPreview = p;
        } catch (e) { tell("Couldn't play it", e.message); return; }
        requestAnimationFrame(animate);
    }

    function animate() {
        const p = playingPreview;
        if (!p) return;
        if (!sound) { playingPreview = null; drawFace(); return; }
        const now = Math.max(0, audioCtx.currentTime - sound.t0);
        if (now > sound.duration) { playingPreview = null; drawFace(); return; }
        const f = Math.floor(now * 1000 / p.stepMs);
        const shift = Math.round((p.leadMs + p.syncMs) / p.stepMs);
        const v = p.track[f - shift];
        drawFace(v === undefined ? PHONEMES.indexOf('rest') : Number(v), cfg.blink && p.blinkSet.has(f));
        requestAnimationFrame(animate);
    }

    $('so-test').addEventListener('click', async () => {
        try { await call('test'); toast('Watch the faces: rest, then AI, E, etc, FV, L, MBP, O, U, WQ, one a second.'); }
        catch (e) { tell("Can't show the shapes now", e.message); }
    });

    let start = 'home';
    try { start = localStorage.getItem('shoutouts-page') || 'home'; } catch (e) { /* private mode */ }
    go(root.querySelector('.w-page[data-page="' + start + '"]') ? start : 'home');
    refresh();
    setInterval(() => { if (!document.hidden) refresh(); }, 2000);
})();
</script>
