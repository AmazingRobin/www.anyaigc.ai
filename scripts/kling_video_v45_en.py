"""English copy for the Kling Video 4.5 Preview page (overseas wording).

Imported by scripts/kling_video_v45.py. The English page is the translation source for
ja / ko / es / de, so it follows the overseas rules confirmed on 2026-11-17:
invoices are self-service in the console, no VAT / bank transfer / contract wording,
no mainland-China access claim, no SLA, no group names, no discount-vs-official claim.

Facts come from drafts/kling-video-v4.5/docs-notes.md (AnyAIGC API) and official-notes.md
(Kling). Every fact here has a counterpart in the Chinese table TZ. Not written on purpose:
concurrency, 4K / HDR / 720p as features, reference images / videos, subjects, voices,
multi-keyframes, official prices, member prices, the number of dialogue languages.
"""


def build(SUPPORT, PRICING, DOC, OFFICIAL_FEATURE, OFFICIAL_NOTE, CONSOLE, MODEL, NAME, P_DRAFT, P_FINAL, HERO_VIDEO):
    return dict(
        per_second="second",
        curl_c1="# Query the draft with the returned data.task_id",
        title="Kling Video 4.5 Preview API Pricing | From $0.0785/s - AnyAIGC",
        desc=(f"Kling Video 4.5 Preview API from ${P_DRAFT}/second: 3-45 s clips with native audio and multilingual "
              "dialogue, 480p drafts to 1080p finals. Self-service invoices."),
        keywords=("Kling Video 4.5 Preview API,Kling 4.5 API,Kling 4.5 Preview API,kling-video-v4.5-preview,"
                  "Kling 4.5 API pricing,Kling 4.5 draft mode,Kling 4.5 API key,Kling 4.5 API for business,Kling API"),
        h1="Kling Video 4.5 Preview API",
        eyebrow="Kling · AI video",
        lead=("Kling Video 4.5 Preview is the preview version of a video generation model released by Kling AI on "
              "December 14, 2026. Its release note says it is open for all creators to try. One clip runs 3–45 seconds "
              "with native audio and dialogue in dozens of languages, and you can check an idea with a 480p draft "
              "before you render the 1080p final. On AnyAIGC the model name is "
              f"<code>{MODEL}</code>, billed per second, and a 480p draft starts at <strong>${P_DRAFT} / second</strong>."),
        cta="Get an API key",
        price_btn="Pricing",
        facts=[("Model", f"<code>{MODEL}</code>"), ("Draft price", f"from ${P_DRAFT} / second"),
               ("Output", "3–45 s · 480p / 1080p"), ("Self-service invoices", "Yes")],
        cap_kicker="MODEL CAPABILITIES",
        cap_h2="What Kling Video 4.5 Preview can do",
        cap_p=("Based on Kling's official material and the AnyAIGC API reference. Request parameters follow the API "
               "reference, and a capability that is not listed here does not mean it is supported."),
        caps=[
            ("3–45 seconds per clip", "Text-to-video and image-to-video both return a clip of 3 to 45 whole seconds. If you leave out duration, the clip is generated and billed as 30 seconds."),
            ("Native audio", "In Kling's description, dialogue, music and sound effects are generated together with the picture, and lip movement follows the dialogue. On the AnyAIGC API the sound parameter is not available and sound=on returns 400, so describe the sound in the prompt."),
            ("Multilingual dialogue", "Kling describes dialogue in dozens of languages, and characters can switch language mid-conversation. Write each character's lines, language and accent in the prompt."),
            ("480p draft to 1080p final", "Try different takes cheaply with a 480p draft, then pass the draft's draft_id to render the 1080p final. Prompt, source images, aspect ratio and duration carry over from the draft."),
            ("First and last frames", "Image-to-video takes image as the first frame and an optional image_tail as the last frame. You cannot send the last frame alone. Text-to-video does not accept image or image_tail."),
            ("Aspect ratio", "Text-to-video accepts 16:9, 9:16, 1:1 and 21:9. In image-to-video the aspect ratio follows the first frame, and aspect_ratio has no effect."),
        ],
        use_h2="Use cases",
        uses=[
            ("Draft first, then finalize", "Compare several takes of an ad or short-drama idea at 480p, and pay for a 1080p final only on the one you pick."),
            ("Long takes and continuous scenes", "Up to 45 seconds per clip suits one-take shots and continuous action, with no need to stitch several clips."),
            ("Multilingual dialogue videos", "Run one script in different languages and accents to make voiceovers, scenes and product intros for each market."),
            ("First-to-last-frame transitions", "Pin the opening and closing frames to build transitions, transformations and product reveals."),
        ],
        price_h2="Kling Video 4.5 Preview API pricing",
        billing=[("Per second", "Drafts and finals are billed separately"), ("480p / 1080p", "Two quality tiers, no 4K"),
                 ("Invalid requests are free", "Rejected parameters return 400"), ("One balance", "One key for 300+ models")],
        th=("Operation", "Model", "Price (USD)"),
        rows=[("Text / image to video · 480p draft (3–45 s)", P_DRAFT),
              ("Text / image to video · 1080p direct (3–45 s)", P_FINAL),
              ("Draft to final · 1080p (duration follows the draft)", P_FINAL)],
        formula=("A draft and a final are two separate submissions, each billed on its own: a draft costs the 480p price × duration, "
                 "and a final costs the 1080p price × the draft's duration. If you omit resolution the clip renders directly at 1080p, "
                 "so a draft is not a required step."),
        note="Prices are the lowest listed in the model catalog, in USD. The model catalog has the live price.",
        cost_h2="Cost examples",
        costs=[
            ("5-second 480p draft", f"5 × ${P_DRAFT}", "$0.3925"),
            ("5-second draft, then a 1080p final", f"5 × ${P_DRAFT} + 5 × ${P_FINAL}", "$1.856"),
            ("10-second 1080p direct", f"10 × ${P_FINAL}", "$2.927"),
        ],
        catalog="View in the model catalog",
        flow_h3="From draft to final in two steps",
        flow=[("STEP 1", "Submit a 480p draft", "text2video or image2video with resolution set to 480p. Save the task_id of the draft task once it succeeds.", f"${P_DRAFT} / second"),
              ("STEP 2", "Render the 1080p final from the draft", "draft2video takes only model_name and draft_id. Prompt, source images, aspect ratio and duration carry over from the draft.", f"${P_FINAL} / second")],
        flow_skip="If you do not need a draft, call text2video or image2video without resolution (it defaults to 1080p) or with resolution set to 1080p.",
        langs_h3="Dialogue languages Kling lists",
        langs_p=("Kling says dialogue works in dozens of languages. These are the languages listed on its feature page. "
                 "Each language also has accent options, for example American, British and Indian English."),
        langs=["Chinese", "English", "Japanese", "Korean", "Spanish", "German", "Portuguese", "Hindi", "French", "Arabic",
               "Indonesian", "Italian", "Thai", "Vietnamese", "Russian", "Turkish", "Bengali", "Urdu", "Persian", "Malay",
               "Polish", "Dutch", "Swedish", "Greek", "Tamil", "Filipino (Tagalog)"],
        limits_h3="What Kling 4.0 has that 4.5 Preview does not",
        limits_p=("In Kling's official material, 4.5 Preview does not support omni reference, reference images, reference videos, "
                  "subjects, voices or multi-keyframes, and it has no 720p, 4K or HDR. If you need them, use Kling Video V4 "
                  "from the same family."),
        qs_h2="Integrate the Kling Video 4.5 Preview API",
        steps=["Sign up, create an API key and set the ANYAIGC_API_KEY environment variable",
               "POST /kling/v1/videos/text2video to submit a 480p draft, get the task_id and poll until it succeeds",
               "POST /kling/v1/videos/draft2video with the draft_id to render the 1080p final, then poll for the video"],
        qs_note=("Set model_name to \"kling-video-v4.5-preview\". Choose quality with resolution (480p or 1080p). mode is not accepted, and "
                 "parameters such as mode, dynamic_range=hdr, sound=on, reference images and reference videos return 400 (not charged). "
                 "A text-to-video prompt is at most 2500 characters. Poll the query endpoints for results and do not rely on callback_url. "
                 "A draft has an expiry, and an expired draft cannot be used for a final."),
        doc_link="Text-to-video reference", doc_link2="Image-to-video reference",
        doc_link3="Draft-to-final reference", doc_link4="Draft task query reference",
        prompt="An orange cat stretching on a windowsill in afternoon sun, the camera slowly pushes in",
        prompt_i2v="The person turns around and smiles",
        poll="# Poll every 10 seconds; return the result once it succeeds",
        py_step1="# Step 1: submit the 480p draft and wait for it to succeed",
        py_step2="# Step 2: use the draft's task_id as draft_id to render the 1080p final",
        draft_comment="# Step 2: render the 1080p final from the draft; send only model_name and draft_id",
        choose_old="Start with Kling Video, Kling 3.0 Turbo or Kling Video V4 for video generation",
        choose_new="Start with Kling Video, Kling 3.0 Turbo, Kling Video V4 or Kling Video 4.5 Preview for video generation",
        tab_i2v="Image-to-video + first and last frames",
        tab_d2v="Draft to final",
        ent_h2="Kling Video 4.5 Preview API for teams and enterprises",
        ent_p="A clear process for procurement, finance and engineering teams.",
        ent=[("Self-service invoices", "Issue them yourself", "Issue an invoice in the console for the amount you actually topped up, whenever you need one."),
             ("Dedicated support", "Account and technical contact", "A dedicated support and technical contact to help with integration, migration and routine troubleshooting.")],
        pay_label="Payment methods",
        pay="WeChat Pay · Alipay · USDT · Credit card",
        sales="Talk to sales",
        trial="Start with a free account",
        trust_h2="Why teams trust AnyAIGC",
        trust=["5M free tokens for new accounts", "Top up from $1; unused balance refundable, no fee",
               "Official model channels, no substitutes",
               'No persistent storage of prompts or outputs, no training (<a href="/privacy">privacy policy</a>)',
               "Per-request usage log and per-key spend caps",
               f'24/7 <a href="{SUPPORT}">support</a>'],
        trust_cta="Sign up for 5M free tokens",
        fam_h2="Choose a Kling model",
        fam_p="Pick by task first, whether that is images, video generation, control, audio or assets, then compare modes, durations and prices.",
        faq_h2="Kling Video 4.5 Preview API FAQ",
        faq=[
            ("How much does the Kling Video 4.5 Preview API cost?",
             f"It is billed per second: a 480p draft is ${P_DRAFT} / second, a 1080p final is ${P_FINAL} / second, and rendering a final from a draft is also ${P_FINAL} / second. "
             "Prices are in USD and are the lowest listed in the model catalog. The model catalog has the live price."),
            ("What is the model name, and is it a final release?",
             f"The AnyAIGC model name is {MODEL}. Kling calls it only Kling 4.5 Preview. It was released on December 14, 2026 as a preview, and Kling says the full version is still being refined, "
             "so parameters and capabilities may change. Follow Kling's official material and the API reference."),
            ("What are drafts and finals? Do I have to make a draft first?",
             "A draft is a low-cost 480p version for checking an idea. Once you like it, call draft2video with the draft task's task_id (the draft_id) to render a 1080p final. "
             "Prompt, source images, aspect ratio and duration carry over from the draft. A draft is not required: if you omit resolution, the clip renders directly at 1080p. "
             "A draft and a final are two separate submissions, each billed on its own."),
            ("Which endpoints do I call?",
             "Text-to-video is POST /kling/v1/videos/text2video, image-to-video is POST /kling/v1/videos/image2video, and draft to final is POST /kling/v1/videos/draft2video. "
             "All three take model_name kling-video-v4.5-preview, and each has its own GET endpoint to poll. The API host is https://anyaigc.ai and the header is Authorization: Bearer <API Key>."),
            ("How long can a video be? Are there aspect ratio limits?",
             "duration is a whole number of seconds from 3 to 45. If you omit it, the clip is generated and billed as 30 seconds. For text-to-video, aspect_ratio can be 16:9, 9:16, 1:1 or 21:9. "
             "For image-to-video the aspect ratio follows the first frame and aspect_ratio has no effect. Set quality with resolution: 480p or 1080p."),
            ("Does it support audio and multilingual dialogue?",
             "In Kling's description, 4.5 Preview generates dialogue, music and sound effects together with the picture, supports dialogue in dozens of languages, and lets characters switch language mid-conversation. "
             "On the AnyAIGC API the sound parameter is not available and sound=on returns 400, so write the sound and the lines in the prompt and name each character's language and accent."),
            ("How do I use first and last frames?",
             "Use the image-to-video endpoint: send the first frame in image and, optionally, the last frame in image_tail. You cannot send the last frame alone. "
             "Images can be jpg, jpeg or png, at most 10 MB, at least 300 px on each side, with an aspect ratio between 1:2.5 and 2.5:1. Text-to-video returns 400 if image or image_tail is not empty."),
            ("Which parameters are not supported?",
             "mode is not accepted. dynamic_range=hdr, sound=on, multi_shot, camera_control, voice_list, element_list and video_list return 400 and are not charged. "
             "In Kling's material, 4.5 Preview also has no reference images, reference videos, subjects, omni reference, 4K or HDR. Use Kling Video V4 if you need them."),
            ("How do I get the result?",
             "The API is asynchronous: a submission returns a task_id, which you poll on the matching query endpoint. When the status is succeed, read the video URL from data.task_result.videos. "
             "Poll for the result and do not rely on callback_url. Task status values and response fields follow the API reference."),
            ("How long is a draft kept?",
             "A draft has an expiry, and an expired draft can no longer be used for a final. The exact length follows Kling's official material and the API reference, so render the final soon after you approve a draft."),
            ("Can I use the videos commercially?",
             "Usage rights and the content policy follow Kling's official terms. When you use reference images, photos of people or other material, you should own the rights or hold a license for them."),
            ("Can I get an invoice from AnyAIGC?",
             "Yes. You can issue invoices yourself in the console, for the amount you actually topped up."),
            ("Which payment methods are supported?",
             "You can top up with WeChat Pay, Alipay, USDT or a credit card. Your balance is in USD and works across every model on the platform. Invoices can be issued in the console for the amount you topped up."),
            ("Is there free trial credit for new users?",
             "Yes. New accounts get 5 million tokens of trial credit, so you can test before deciding to top up. Top-ups start at $1."),
            ("Can I get a refund on my balance?",
             "Yes. Unused balance can be refunded with no fee. Contact support to start a refund."),
            ("Are these the real models? Is my data safe?",
             "Requests go to official model channels, never cheaper or reverse-engineered substitutes. Unless the law requires it, we do not persistently store your prompts or outputs or use them for training, "
             "and the console shows the cost of every request."),
        ],
        final_h2="Start using Kling Video 4.5 Preview",
        final_p="Sign up and get 5M trial tokens.",
        links=[("All Kling models", "/en/models/kling"), ("All model guides", "/en/models/"),
               ("Model catalog", PRICING), ("Video generation API comparison", "/en/video-api")],
        nav=["Models", "Model catalog", "Pricing", "Enterprise", "API docs"],
        foot_brand="API access to 300+ models through one Base URL and one API key.",
        foot=[("Product", [("Model guides", "/en/models/"), ("Model catalog", PRICING), ("Console", CONSOLE)]),
              ("Resources", [("API docs ↗", DOC["t2v"]), ("Kling 4.5 feature page ↗", OFFICIAL_FEATURE),
                             ("Kling 4.5 release note ↗", OFFICIAL_NOTE), ("Contact us", SUPPORT)]),
              ("Legal", [("Privacy", "/en/privacy"), ("Terms", "/en/terms")])],
        legal=("© 2026 AnyAIGC. Kling is a trademark of Kuaishou. The sample video comes from Kling's official Kling 4.5 Preview "
               "feature page and belongs to its rights holder. AnyAIGC is an independent API provider and is not affiliated "
               "with Kuaishou Kling. Commercial use follows Kling's official terms."),
        crumbs=["Home", "Model guides", "Kling", NAME],
        fam_name=NAME,
        fam_sub="3–45 s · native audio · draft to final",
        hub_desc="Kling 4.5 Preview: 3–45 second clips with native audio and multilingual dialogue, from 480p drafts to 1080p finals",
        hub_tags=["Video", "3–45 s", "Native audio", "Draft to final"],
        hub_price=f"From ${P_DRAFT} / second",
        media_label="Official Kling 4.5 Preview sample video",
        media_caption=(f'Official sample video from the <a href="{OFFICIAL_FEATURE}" target="_blank" rel="noopener">'
                       "Kling 4.5 Preview feature page</a>. It belongs to its rights holder."),
    )
