# audio-transcript

Transcreve todos os arquivos `.mp3` da pasta `input/` para `.txt` em `output/`, usando [faster-whisper](https://github.com/SYSTRAN/faster-whisper). O idioma padrão é **português do Brasil** (`pt-br`).

## Pré-requisitos

- Python 3.10+
- **FFmpeg** no `PATH` (necessário para decodificar MP3)

No Windows:

```powershell
winget install Gyan.FFmpeg
```

Ou baixe em [ffmpeg.org](https://ffmpeg.org/download.html) e adicione a pasta `bin` ao `PATH`.

## Instalação

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Na primeira execução, o modelo Whisper será baixado automaticamente.

## Uso

1. Coloque os `.mp3` em `input/`
2. Execute:

```powershell
python transcribe.py
```

Os arquivos `.txt` aparecem em `output/`.

### Exemplos

```powershell
# Padrão: input/ → output/, idioma pt-br
python transcribe.py

# Pastas customizadas
python transcribe.py -i ".\meus-audios" -o ".\textos"

# Modelo maior (mais preciso, mais lento)
python transcribe.py --model medium

# Outro idioma (código ISO, ex.: inglês)
python transcribe.py --language en

# Forçar CPU ou GPU
python transcribe.py --device cuda
```

### Idioma (pt-br)

O Whisper não possui código regional `pt-br`; ele usa **`pt`** para português (válido para áudio em português brasileiro). O script aceita `pt-br` (padrão) e converte automaticamente para `pt` na API.

Aliases aceitos: `pt-br`, `pt_br`, `pt`, `portuguese`, `portugues`.

### Opções

| Opção | Padrão | Descrição |
|-------|--------|-----------|
| `-i`, `--input` | `input` | Pasta com os arquivos `.mp3` |
| `-o`, `--output` | `output` | Pasta onde salvar os `.txt` |
| `--model` | `small` | Modelo Whisper (`tiny`, `base`, `small`, `medium`, `large-v3`, etc.) |
| `--language` | `pt-br` | Idioma da transcrição (convertido para `pt` no Whisper) |
| `--device` | `auto` | `auto`, `cpu` ou `cuda` |
