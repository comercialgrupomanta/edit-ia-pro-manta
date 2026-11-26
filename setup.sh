#!/usr/bin/env bash
# Prepara o EDIT IA PRO no ambiente de nuvem do Claude (Linux). Uso: bash setup.sh
set -u
R="$(cd "$(dirname "$0")" && pwd)"
SKILL="$R/editor-video"
mkdir -p "$HOME/.editor-video"
CHROME="$(ls -d /opt/pw-browsers/chromium-*/chrome-linux64/chrome 2>/dev/null | head -1)"
[ -z "$CHROME" ] && CHROME="$(find / -name chrome -type f -path '*chrome-linux64*' 2>/dev/null | head -1)"
cat > "$HOME/.editor-video/env.sh" <<ENV
export SKILL="$SKILL"
export HYPERFRAMES_BROWSER_PATH="$CHROME"
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_SKIP_SKILLS=1
export PATH="\$HOME/.local/bin:\$PATH"
ENV
. "$HOME/.editor-video/env.sh"
command -v uv >/dev/null || pip install --break-system-packages -q uv
command -v ffmpeg >/dev/null || echo "FALTA: ffmpeg"
( cd "$SKILL" && uv sync -q ) && echo "ok: bibliotecas da skill"
( cd /tmp && npx --yes hyperframes@0.8.231 --version >/dev/null 2>&1 ) && echo "ok: hyperframes 0.8.231"
[ -x "$CHROME" ] && echo "ok: navegador $CHROME" || echo "FALTA: navegador (chromium do playwright)"
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 8 https://huggingface.co || true)
if [ "$code" = "200" ]; then echo "ok: huggingface liberado (transcrição funciona)"; else echo "AVISO: huggingface.co bloqueado — transcrição não baixa o modelo. Liberar em claude.ai > Configurações > Capacidades (huggingface.co, hf.co)"; fi
echo "Pronto. Em cada comando: . ~/.editor-video/env.sh"
