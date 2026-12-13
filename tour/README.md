# 音声ツアーの作り方

- 台本：`script_tour.py`（L＝行、TRACKS＝10トラック）
- 声：Style-Bert-VITS2 2.7 JP-Extra「千曲川さかき」（HuggingFace `itoolsjp/Style-Bert-VITS2-Voice-Assets`、無料・個人/商用可）＋ BERT `ku-nlp/deberta-v2-large-japanese-char-wwm`。モデルは `/home/claude/voices/` に置く。
- 設定：`sbgen.py guide`（length 1.04・引用 1.1・sdp 0.3・intonation 1.02・pitch 0.95、キャンパス案内の文を assist_text 重み0.6）。読み直しは sbgen.py の YOMI。
- 手順：`python3 sbgen.py guide s_guide` → `python3 asr2.py s_guide`（聞き取り確認、＊の行）→ `python3 retake.py <id...>`（3テイクから最良）→ `python3 mk.py s_guide out_guide` → `audio/t*.mp3` と `tour-data.js` を差し替え。
- 旧版：VOICEVOX 青山龍星（`check.md`・`asr.txt` はその時の確認表）。
