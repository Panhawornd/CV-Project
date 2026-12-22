"""Dark editor theme and layout styles for the OCR workspace."""

import gradio as gr


THEME = gr.themes.Base(
    primary_hue="blue",
    secondary_hue="slate",
    neutral_hue="slate",
    font=["system-ui", "Segoe UI", "sans-serif"],
    font_mono=["Cascadia Code", "Consolas", "monospace"],
).set(
    body_background_fill="#1e1e1e",
    body_background_fill_dark="#1e1e1e",
    body_text_color="#cccccc",
    body_text_color_dark="#cccccc",
    body_text_color_subdued="#858585",
    body_text_color_subdued_dark="#858585",
    background_fill_primary="#1e1e1e",
    background_fill_primary_dark="#1e1e1e",
    background_fill_secondary="#252526",
    background_fill_secondary_dark="#252526",
    block_background_fill="#252526",
    block_background_fill_dark="#252526",
    block_border_color="#3c3c3c",
    block_border_color_dark="#3c3c3c",
    block_border_width="1px",
    block_border_width_dark="1px",
    block_shadow="none",
    block_shadow_dark="none",
    block_radius="6px",
    block_padding="0px",
    border_color_primary="#3c3c3c",
    border_color_primary_dark="#3c3c3c",
    color_accent="#0078d4",
    color_accent_soft="#264f78",
    color_accent_soft_dark="#264f78",
    input_background_fill="#181818",
    input_background_fill_dark="#181818",
    input_background_fill_focus="#181818",
    input_background_fill_focus_dark="#181818",
    input_border_color="#454545",
    input_border_color_dark="#454545",
    input_border_color_focus="#0078d4",
    input_border_color_focus_dark="#0078d4",
    input_placeholder_color="#858585",
    input_placeholder_color_dark="#858585",
    input_radius="4px",
    button_primary_background_fill="#ff5f57",
    button_primary_background_fill_dark="#ff5f57",
    button_primary_background_fill_hover="#ff5f57",
    button_primary_background_fill_hover_dark="#ff5f57",
    button_primary_border_color="#ff5f57",
    button_primary_border_color_dark="#ff5f57",
    button_primary_text_color="#ffffff",
    button_primary_text_color_dark="#ffffff",
    button_primary_text_color_hover="#ffffff",
    button_primary_text_color_hover_dark="#ffffff",
    button_secondary_background_fill="#2d2d30",
    button_secondary_background_fill_dark="#2d2d30",
    button_secondary_background_fill_hover="#2d2d30",
    button_secondary_background_fill_hover_dark="#2d2d30",
    button_secondary_border_color="#454545",
    button_secondary_border_color_dark="#454545",
    button_secondary_text_color="#cccccc",
    button_secondary_text_color_dark="#cccccc",
    button_secondary_text_color_hover="#ffffff",
    button_secondary_text_color_hover_dark="#ffffff",
    button_medium_radius="4px",
    button_medium_text_size="0.875rem",
    button_medium_text_weight="600",
)


CSS = """
html, body, gradio-app {
    min-height: 100%;
    background: #1e1e1e !important;
    color: #cccccc;
    color-scheme: dark;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    scrollbar-width: none;
}

*, *::before, *::after {
    box-sizing: border-box;
    scrollbar-width: none !important;
}

.gradio-container {
    width: 100%;
    max-width: 1480px !important;
    min-height: 100vh;
    margin-inline: auto;
    padding: 0 !important;
    background: #1e1e1e !important;
    color: #cccccc !important;
}

#ide-shell, #workspace, #editor, #work-panels {
    width: 100%;
    max-width: 100%;
    min-width: 0;
}
#ide-shell {
    width: calc(100% + 64px) !important;
    max-width: none !important;
    min-height: 100vh;
    margin-inline: -32px !important;
    gap: 0 !important;
    padding: 0 !important;
}

#titlebar {
    width: 100%;
    min-height: 46px;
    align-items: center;
    gap: 12px !important;
    padding: 0 20px;
    background: #2d2d30;
    border-bottom: 1px solid #3c3c3c;
}

#titlebar-brand, #titlebar-search, #titlebar-balance, #breadcrumb, #editor-heading,
#editor-description, .panel-label {
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

#titlebar-brand, #titlebar-balance {
    min-width: 0 !important;
    padding: 0 !important;
    border: 0 !important;
    background: transparent !important;
}
#titlebar-brand { flex: 0 0 210px !important; }
#titlebar-balance { flex: 0 0 210px !important; }
#titlebar-brand .app-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    min-height: 32px;
}
.window-controls { display: flex; align-items: center; gap: 6px; }
.window-dot { width: 10px; height: 10px; border-radius: 50%; }
.dot-close { background: #ff5f57; }
.dot-minimize { background: #febc2e; }
.dot-maximize { background: #28c840; }
.app-name { color: #d6d6d6; font-size: 0.8125rem; font-weight: 600; }

#titlebar-search {
    position: relative;
    flex: 0 1 440px !important;
    min-width: 0 !important;
    max-width: 100%;
    margin-inline: auto;
    padding: 0 !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
}
#titlebar-search .wrap {
    width: 100% !important;
    min-height: 32px !important;
    margin: 0 !important;
    padding: 0 !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
}
#titlebar-search input, #titlebar-search textarea {
    box-sizing: border-box !important;
    width: 100%;
    height: 32px !important;
    min-height: 32px !important;
    max-height: 32px !important;
    padding: 5px 38px !important;
    overflow: hidden;
    border: 1px solid #40434a !important;
    border-radius: 10px !important;
    background: #23252a !important;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23858b95' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='10.8' cy='10.8' r='6.8'/%3E%3Cpath d='m16 16 4.5 4.5'/%3E%3C/svg%3E") !important;
    background-repeat: no-repeat !important;
    background-position: 14px center !important;
    background-size: 16px 16px !important;
    color: #b9bec8 !important;
    font-size: 0.75rem !important;
    line-height: 20px !important;
    resize: none !important;
    text-align: center !important;
    white-space: nowrap;
    text-overflow: ellipsis;
    box-shadow: inset 0 1px 1px rgb(255 255 255 / 3%), 0 1px 2px rgb(0 0 0 / 18%) !important;
}
#titlebar-search input:focus, #titlebar-search textarea:focus {
    border-color: #4a4d55 !important;
    outline: none !important;
    box-shadow: inset 0 1px 1px rgb(255 255 255 / 3%), 0 1px 2px rgb(0 0 0 / 18%) !important;
}
#breadcrumb p, #editor-heading p,
#editor-description p, .panel-label p { margin: 0; }

#workspace { flex: 1; gap: 0 !important; align-items: stretch; }

#editor {
    min-width: 0;
    padding: 28px clamp(24px, 4vw, 56px) 36px !important;
    background: #1e1e1e;
}

#breadcrumb {
    margin-bottom: 18px;
    color: #858585 !important;
    font-size: 0.75rem;
}

#editor-heading { margin: 0 0 8px; }
#editor-heading h1 {
    margin: 0;
    color: #e7e7e7;
    font-size: clamp(1.35rem, 2vw, 1.65rem);
    font-weight: 600;
    letter-spacing: -0.025em;
    line-height: 1.25;
}

#editor-description {
    margin-bottom: 30px;
    color: #a0a0a0 !important;
    font-size: 0.875rem;
    line-height: 1.55;
}

#work-panels { gap: 24px !important; align-items: stretch; }
#source-panel, #result-panel {
    min-width: 0 !important;
    max-width: 100%;
    gap: 10px !important;
}
.panel-label { color: #cccccc !important; font-size: 0.8125rem; font-weight: 600; }

#image-upload {
    height: 320px !important;
    min-height: 320px !important;
    max-height: 320px !important;
    overflow: hidden;
    border: 1px solid #454545 !important;
    border-radius: 6px !important;
    background: #181818 !important;
}
#image-upload .image-container, #image-upload .wrap {
    height: 100% !important;
    min-height: 0 !important;
    background: #181818 !important;
}
#image-upload .image-container {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}
#image-upload img {
    max-width: 100% !important;
    max-height: 100% !important;
    margin: auto !important;
    object-fit: contain !important;
    object-position: center !important;
}
#image-upload:hover, #image-upload:focus-within {
    border-color: #54575f !important;
    background: #181818 !important;
}
#image-upload .image-container:hover, #image-upload .wrap:hover {
    background: #181818 !important;
}
#image-upload button:hover {
    filter: none !important;
    background-color: transparent !important;
}
#image-upload button { min-height: 40px; }

#image-upload.fullscreen {
    position: fixed !important;
    inset: 0 !important;
    z-index: 10000 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 100vw !important;
    height: 100vh !important;
    min-width: 0 !important;
    min-height: 0 !important;
    max-width: 100vw !important;
    max-height: 100vh !important;
    margin: 0 !important;
    padding: 0 !important;
    overflow: hidden !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: #1e1e1e !important;
}
#image-upload.fullscreen .image-container {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 100% !important;
    height: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    background: #1e1e1e !important;
}
#image-upload.fullscreen .image-container > button {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 100% !important;
    height: 100% !important;
    min-width: 0 !important;
    min-height: 0 !important;
}
#image-upload.fullscreen .image-frame {
    flex: 0 1 auto !important;
    width: min(72vw, 1100px) !important;
    height: min(72vh, 820px) !important;
}
#image-upload.fullscreen img {
    width: 100% !important;
    height: 100% !important;
    max-width: 100% !important;
    max-height: 100% !important;
    object-fit: contain !important;
    object-position: center !important;
}

#image-upload .image-container:fullscreen,
#image-upload .image-container:-webkit-full-screen {
    position: fixed !important;
    inset: 0 !important;
    z-index: 10000 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 100vw !important;
    height: 100vh !important;
    min-width: 0 !important;
    max-width: 100vw !important;
    max-height: 100vh !important;
    overflow: hidden !important;
    padding: 6vh 6vw !important;
    background: #1e1e1e !important;
}
#image-upload .image-container:fullscreen::backdrop,
#image-upload .image-container:-webkit-full-screen::backdrop {
    background: #1e1e1e !important;
}
#image-upload .image-container:fullscreen > button,
#image-upload .image-container:-webkit-full-screen > button {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 100% !important;
    height: 100% !important;
    min-width: 0 !important;
    min-height: 0 !important;
}
#image-upload .image-container:fullscreen .image-frame,
#image-upload .image-container:-webkit-full-screen .image-frame {
    flex: 0 1 auto !important;
    width: min(72vw, 1100px) !important;
    height: min(72vh, 820px) !important;
}
#image-upload .image-container:fullscreen img,
#image-upload .image-container:-webkit-full-screen img {
    width: 100% !important;
    height: 100% !important;
    max-width: 100% !important;
    max-height: 100% !important;
    object-fit: contain !important;
    object-position: center !important;
}

#recognized { min-width: 0; }
#recognized, #recognized .wrap {
    margin: 0 !important;
    padding: 0 !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
}
#recognized textarea {
    box-sizing: border-box !important;
    display: block;
    width: 100%;
    height: 320px !important;
    min-height: 320px !important;
    max-height: 320px !important;
    margin: 0 !important;
    padding: 16px !important;
    border: 1px solid #454545 !important;
    border-radius: 6px !important;
    background: #181818 !important;
    color: #e7e7e7 !important;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 1rem !important;
    line-height: 1.75 !important;
    resize: none !important;
    overflow-y: auto;
    scrollbar-width: none;
}
#recognized textarea::-webkit-scrollbar { display: none; width: 0; height: 0; }
#recognized textarea:focus { border-color: #0078d4 !important; box-shadow: 0 0 0 1px #0078d4 !important; }

#actions { gap: 10px !important; padding-top: 20px; }
#run-button, #clear-button { min-height: 40px; }
#run-button { min-width: 164px !important; }
#clear-button { min-width: 92px !important; }
#run-button button, #run-button {
    border: 1px solid #ff5f57 !important;
    border-radius: 4px !important;
    background: #ff5f57 !important;
    color: #ffffff !important;
    font-size: 0.8125rem !important;
    font-weight: 700 !important;
}
#clear-button button, #clear-button {
    border: 1px solid #454545 !important;
    border-radius: 4px !important;
    background: #2d2d30 !important;
    color: #cccccc !important;
    font-size: 0.8125rem !important;
    font-weight: 600 !important;
}

button:not(:disabled) {
    transition: filter 120ms ease;
}
button:not(:disabled):hover {
    filter: brightness(0.92) !important;
}

button:focus-visible, input:focus-visible, textarea:focus-visible, [role="button"]:focus-visible {
    outline: 2px solid #73b8f5 !important;
    outline-offset: 2px !important;
}

*::-webkit-scrollbar,
*::-webkit-scrollbar-button,
*::-webkit-scrollbar-button:single-button {
    display: none !important;
    width: 0 !important;
    height: 0 !important;
}
input[type="number"] { -moz-appearance: textfield; }
input::-webkit-inner-spin-button,
input::-webkit-outer-spin-button {
    margin: 0;
    -webkit-appearance: none;
}

@media (max-width: 760px) {
    #editor { padding: 24px 20px 30px !important; }
    #work-panels { flex-direction: column !important; gap: 18px !important; }
    #source-panel, #result-panel { width: 100% !important; }
}

@media (max-width: 960px) {
    #titlebar {
        display: grid !important;
        grid-template-columns: minmax(0, 1fr);
        gap: 8px !important;
        padding: 10px 16px !important;
    }
    #titlebar-brand {
        width: 100% !important;
        min-height: 20px;
    }
    #titlebar-search {
        width: min(100%, 560px) !important;
        max-width: 560px !important;
        margin: 0 auto !important;
    }
    #titlebar-balance { display: none !important; }
}

@media (max-width: 620px) {
    #titlebar { padding: 10px 12px !important; }
    .app-brand { gap: 8px !important; }
    .window-controls { gap: 4px; }
    .window-dot { width: 8px; height: 8px; }
    .app-name { font-size: 0.75rem; }
    #titlebar-search input, #titlebar-search textarea {
        padding-inline: 34px !important;
        font-size: 0.6875rem !important;
    }
    #editor { padding: 20px 16px 24px !important; }
    #editor-description { margin-bottom: 22px; }
    #work-panels { gap: 20px !important; }
    #image-upload { height: 260px !important; min-height: 260px !important; max-height: 260px !important; }
    #image-upload .image-container, #image-upload .wrap { height: 100% !important; }
    #image-upload .image-container:fullscreen .image-frame,
    #image-upload .image-container:-webkit-full-screen .image-frame {
        width: 88vw !important;
        height: 78vh !important;
    }
    #image-upload.fullscreen .image-frame {
        width: 88vw !important;
        height: 78vh !important;
    }
    #recognized textarea {
        height: 260px !important;
        min-height: 260px !important;
        max-height: 260px !important;
    }
    #actions { padding-top: 16px; }
}

@media (max-width: 360px) {
    #editor { padding-inline: 12px !important; }
    #titlebar { padding-inline: 10px !important; }
    #titlebar-search input, #titlebar-search textarea {
        padding-inline: 12px !important;
        font-size: 0.625rem !important;
    }
    #run-button { min-width: 136px !important; }
    #clear-button { min-width: 72px !important; }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { scroll-behavior: auto !important; transition-duration: 0.01ms !important; }
}
"""
