# Suno v6.1 更新翻译简报（ja / ko / es / de）

这批只翻译 Suno 专题页 `en/models/suno.html` 里新增或改动的句子，其余句子由翻译记忆库直接回填（已复核）。读者是开发者，要看价格、接口、怎么接入。

## 这次新增了什么（理解上下文用）
- Suno v6.1：新增 `chirp-v6-1`（人声更好、分轨更干净、更好控制）和 `chirp-v6-1-wild`（音色范围更广、变化更多）。生成、续写、分轨都支持。
- 外接音色（custom voice）：上传自己的人声音频创建音色，拿到 `persona_id`，再用 `task: "vox"` 创作。
- 无限续 voice（unlimited voice renewal）：创作请求里带 `metadata_params.myVoiceUrl`，音色失效时自动用原始人声重建，本次创作加收一笔；音色仍有效不加收。
- 歌词 MV（lyrics MV）：按歌词给歌曲生成 MV 视频（MP4），需要传 `clip_id` 和 `music_url`。
- 按 URL 提升音质（生成 WAV）、按 URL 转 MP3：同步返回下载地址。

## 必须原样保留（任何语言都不要翻译、不要改写）
- 品牌与产品名：AnyAIGC、Suno、Persona（作为功能名保留英文）、MIDI、DAW、WAV、MP3、MP4、MV、RPM
- 模型 ID、接口路径、参数与字段名：`chirp-v6-1`、`chirp-v6-1-wild`、`chirp-v6-mini`、`/suno/submit/voice`、`/suno/submit/music`、`/suno/submit/mv-task`、`/suno/submit/wav-by-url`、`/suno/submit/mp3-by-url`、`/suno/submit/voice-check`、`task`、`vox`、`persona_id`、`myVoiceUrl`、`music_url`、`clip_id`、`vocal_start_s`、`vocal_end_s`、`phrase_id`、`verification_url`、`mv`、`suno_music_open`
- 所有代码、命令、JSON、URL、请求头、环境变量；价格、版本号（v6.1）、数字一个都不能改；货币保持 USD / $；小数一律用小数点（$0.0357），西语、德语也不用逗号
- 注释里的示例文字（代码块里的歌词、标题）若是演示内容保持原文

## 新增术语（四种语言统一）
| 英文 | 日本語 | 한국어 | Español | Deutsch |
| :--- | :--- | :--- | :--- | :--- |
| custom voice | カスタムボイス | 커스텀 보이스 | voz personalizada | eigene Stimme (Custom Voice) |
| endless voice（英文页用词，即「无限续 voice」：音色失效时自动重建） | エンドレスボイス（失効したボイスの自動再構築） | 엔드리스 보이스(만료된 보이스 자동 재생성) | voz sin fin (reconstrucción automática de la voz caducada) | Endless Voice (automatischer Neuaufbau einer abgelaufenen Stimme) |
| lyrics MV / Lyrics MV | 歌詞MV | 가사 MV | MV de letras | Lyrics-MV |
| recording verification | 録音による本人確認 | 녹음 인증 | verificación por grabación | Aufnahmeprüfung |
| enhance audio quality | 音質向上 | 음질 향상 | mejorar la calidad de audio | Audioqualität verbessern |
| convert to MP3 | MP3に変換 | MP3로 변환 | convertir a MP3 | in MP3 umwandeln |
| voice has expired | ボイスの有効期限が切れた | 보이스가 만료된 | la voz ha caducado | Stimme ist abgelaufen |
| vocals (stem) | ボーカル | 보컬 | voz | Gesang |
| stems | ステム | 스템 | stems | Stems |
| per request | 1回あたり | 1회당 | por petición | pro Anfrage |

其余术语沿用已复核译文：提示词 = プロンプト / 프롬프트 / prompt / Prompt，APIキー / API 키 / clave de API / API-Schlüssel，Persona 写英文。

## 风格
- 开发者文档语气：直接、具体、短句。不要营销腔，不要原文没有的夸张词。
- 原文没有的承诺、数字、功能一律不加。不写 SLA、可用率、企业专属线路、中国大陆访问、增值税、对公转账、签合同。发票只写“在控制台自助开具”。
- 「v6.1 人声更好、分轨更干净、更好控制」按字面译，不要加“业界领先”之类的话。
- 韩语：합니다体，疑问句「~입니까/합니까」；WeChat Pay、Alipay 写英文名。日语：です・ます体，APIキー不带空格，原文没有 about 的地方不加「約」。西语：通用西语，统一 tú 或无人称，请求统一用 petición，vídeo 带重音。德语：统一 Sie，复合词连写，Anfrage 全文统一，按钮和短标签 ≤ 28 个字符。
- title 显示宽度 ≤ 64（日韩汉字假名谚文各算 2）或 ≤ 65 字符（西德）；meta description 日韩 60–240 宽度、西德 120–160 字符，并提到发票（自助开票）。
