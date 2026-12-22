"""English copy for the Kling Image 4.0 page (overseas wording).

Imported by scripts/kling_image_v4.py. The English page is the translation source for
ja / ko / es / de, so it follows the overseas rules confirmed on 2026-11-17:
invoices are self-service in the console, no VAT / bank transfer / contract wording,
no mainland-China access claim, no SLA, no group names, no discount-vs-official claim.
"""

P2K, P4K, P8K, PREF = "0.0750", "0.1119", "0.1868", "0.00357"
LONG_ROWS = [
    ("Long image · Web page 1K", "0.6533"), ("Long image · Web page 2K", "0.7092"),
    ("Long image · E-commerce short 1K", "0.2797"), ("Long image · E-commerce short 2K", "0.3356"),
    ("Long image · E-commerce medium 1K", "0.5593"), ("Long image · E-commerce medium 2K", "0.6533"),
    ("Long image · E-commerce long 1K", "0.9330"), ("Long image · E-commerce long 2K", "1.026"),
]


def build(SUPPORT, PRICING, DOC, OFFICIAL, CONSOLE, MODEL, DOC_LONG=None):
    return dict(
        title="Kling Image 4.0 API Pricing | Native 8K, Sets - AnyAIGC",
        desc=(f"Kling Image 4.0 (kling-image-v4) API from ${P2K} per 2K image. Native 2K/4K/8K, multi-reference, "
              "image sets and e-commerce long images. Self-service invoices."),
        keywords=("Kling Image 4.0 API,kling-image-v4,Kling Image API pricing,Kling Image 4.0 long image API,"
                  "Kling Image 4.0 API for business,Kling image generation API,Kling API"),
        h1="Kling Image 4.0 API",
        eyebrow="Kling · AI images",
        lead=("Kling Image 4.0 is Kuaishou Kling's image generation model. It handles text-to-image, image-to-image, "
              "up to 10 references, image sets, native 2K/4K/8K output, and long images for e-commerce detail pages "
              "and web design. On AnyAIGC the model name is <code>kling-image-v4</code> and a 2K single image or set "
              f"starts at <strong>${P2K} per image</strong>. Failed requests are not billed."),
        cta="Get an API key",
        price_btn="Pricing",
        facts=[("Model", f"<code>{MODEL}</code>"), ("2K price", f"from ${P2K} / image"),
               ("Output", "2K · 4K · 8K"), ("Invoices", "Self-service")],
        cap_kicker="MODEL CAPABILITIES",
        cap_h2="What Kling Image 4.0 can do",
        cap_p=("Text-to-image, image-to-image, image sets and long images share one request format. You pick a "
               "resolution tier (2K, 4K, 8K); Kling does not publish exact pixel sizes."),
        caps=[
            ("Camera-like realism", "Natural light, skin and material texture, expressions and poses that look closer to a photo. Suits portraits, lifestyle photography and cinematic stills."),
            ("Native 8K output", "Single images and sets support 2k, 4k and 8k. Long images support 1k and 2k only. 8K leaves room for large displays and cropping."),
            ("Text and typography", "Up to 2,000 characters of generated text per image. Name the headline, subtitle, small print and position in the prompt, or ask for a font such as \"Font: Nova Grid\"."),
            ("Multiple references and subjects", "Up to 10 references and subjects in total. Give each an id, then say in the prompt what each one is for with @id: a person, an outfit, a product or a style."),
            ("Related image sets", "One prompt can return 2 to 10 separate images with a consistent look. Set series_amount to a number or to auto and let the model plan the set."),
            ("E-commerce detail pages", "One call returns one complete long image. Send 1 to 3 product images and pick short, medium or long."),
            ("Web page design", "One call returns one complete page-design image. Add one style reference and one subject reference, or send a prompt only."),
            ("Image-to-image and style transfer", "A reference image plus a prompt re-creates the picture: new background, new style, a three-view sheet. It is not a pixel-exact edit of the original."),
            ("Async tasks and callbacks", "A request returns a task ID. Poll for it, or set a callback URL. Use your own order number as the task ID if you prefer. Task queries are free."),
        ],
        use_h2="Use cases",
        uses=[
            ("E-commerce pages and product shots", "Upload 1 to 3 product images and get a full detail page, or generate a main shot, details and scenes as one set."),
            ("Posters and brand visuals", "Specify copy, font, position and hierarchy for posters, promotions and greeting cards."),
            ("Storyboards and character design", "Keep characters, clothing and scenes consistent with series mode, and describe each shot in turn."),
            ("Picture books and slide pages", "One complete picture per page with a shared style and font, for picture books, course pages and decks."),
            ("Multilingual marketing assets", "The same products and layouts in the text languages Kling lists: Simplified and Traditional Chinese, English, Japanese, Korean, Spanish and Portuguese."),
            ("Fast creative checks", "Test the composition and copy at 2K first, then render the final image at 4K or 8K."),
        ],
        price_h2="Kling Image 4.0 API pricing",
        billing=[("Per image", "Single images and sets cost the same"), ("Reference images extra", f"${PREF} each"),
                 ("Failed requests are free", "Task queries are free"), ("One balance", "One key for 300+ models")],
        th=("Operation", "Model", "Price (USD)"),
        per_image="image",
        groups=[
            ("Single images and sets (text-to-image, image-to-image, series)", [
                ("Single image or set 2K", P2K), ("Single image or set 4K", P4K), ("Single image or set 8K", P8K)]),
            ("Reference input", [("Reference image or subject (each input image; one subject counts as one reference image)", PREF)]),
            ("Long images (one complete long image per call)", LONG_ROWS),
        ],
        formula=("Cost per request = output images × tier price + reference images × reference price. Series mode with auto "
                 "reserves 10 images first and settles on the actual count. E-commerce detail pages need 1 to 3 product images."),
        note="Prices are the lowest listed in the model catalog, in USD. Failed requests are not billed. The model catalog has the live price.",
        cost_h2="Cost examples",
        costs=[
            ("4 images at 2K in one request", f"4 × ${P2K}", "$0.3000"),
            ("One 4K image with 2 reference images", f"${P4K} + 2 × ${PREF}", "$0.11904"),
            ("E-commerce page, medium 2K, 1 product image", f"$0.6533 + ${PREF}", "$0.65687"),
        ],
        catalog="View in the model catalog",
        qs_h2="Integrate the Kling Image 4.0 API",
        steps=["Sign up, create an API key and set ANYAIGC_API_KEY",
               "POST /kling/image-generation/kling-4.0 to submit a task and get data.id",
               "Poll GET /kling/tasks?task_ids=... and download the images when status is succeeded"],
        qs_note=("The model is chosen by the path, so there is no model_name field. contents must hold exactly one prompt. "
                 "Cite references and subjects with @id, up to 10 in total. Long images use the second endpoint and a skill: "
                 "ecommerce needs 1 to 3 product images, webpage takes at most one style and one subject reference. "
                 "Long images reject n, series_amount and aspect_ratio with a 400 and no charge. Result links expire, so download promptly."),
        doc_link="Image Generation 4.0 API reference",
        long_link="Long Image Generation 4.0 reference",
        query_link="Task query reference",
        prompt="An orange cat sitting on a windowsill in afternoon light, film look",
        poll="# Poll every 5 seconds; print the image URLs once status is succeeded",
        curl_comment="# Query the result with the returned data.id",
        series_prompt="Use @heroine for the person and @peach_forest for the scene. Make 4 consistent fantasy-drama storyboard frames in one style.",
        long_prompt="Make an e-commerce detail page for this thermos, highlighting 12-hour heat retention and light weight",
        series_tab="Image set + references (JSON)",
        long_tab="E-commerce long image (JSON)",
        ent_h2="Kling Image 4.0 API for teams and enterprises",
        ent_p="A clear process for procurement, finance and engineering teams.",
        ent=[("Self-service invoices", "Issue them yourself", "Issue an invoice in the console for the amount you actually topped up, whenever you need one."),
             ("Dedicated support", "Account and technical contact", "A dedicated support and technical contact for integration and day-to-day questions.")],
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
        fam_p="Pick by task first, whether that is images, video generation, control, audio or assets, then compare modes and prices.",
        faq_h2="Kling Image 4.0 API FAQ",
        faq=[
            ("How much does the Kling Image 4.0 API cost?",
             f"It is billed per image: single images and sets cost ${P2K} at 2K, ${P4K} at 4K and ${P8K} at 8K. Each reference image or subject adds ${PREF}. "
             "E-commerce and web-page long images are priced by skill, length and resolution; see the table above. Prices are in USD, failed requests are not billed, and the model catalog has the live price."),
            ("What is the model name, and is it the same as the Kling 4.0 video model?",
             f"The AnyAIGC model name is {MODEL}. The path selects the model, so you do not send model_name. It is not the Kling 4.0 video model: "
             "images use /kling/image-generation/kling-4.0 and /kling/long-image-generation/kling-4.0, and video uses a different set of endpoints."),
            ("What is the difference between a single image and an image set? How many images can I request?",
             "Single mode (settings.result_type=single, the default) returns 1 to 9 images, set with n, default 1. Series mode (result_type=series) returns 2 to 10 related images, set with series_amount, default 4, "
             "or auto to let the model plan the count. n has no effect in series mode. A three-view sheet or a four-panel grid inside one picture is still a single image."),
            ("Which resolutions and aspect ratios are supported?",
             "Single images and sets support 2k, 4k and 8k, default 2k. Long images support 1k and 2k, default 1k. Single images and sets accept auto, 16:9, 9:16, 1:1, 4:3, 3:4, 3:2, 2:3 and 21:9. "
             "Long images do not use aspect_ratio. Resolution is a quality tier, and Kling does not publish exact pixel sizes."),
            ("How many reference images can I send, and how do I cite them?",
             "References and subjects together are capped at 10. Give each asset an id that is unique within the task, then describe its role in the prompt with @id, for example \"person from @person, outfit from @outfit\". "
             "Assets you do not cite still act as references. Images must be JPG, JPEG or PNG, at most 30 MB, at least 300 px on each side, with an aspect ratio between 2:5 and 5:2."),
            ("Which languages can it render in an image? Can it write long passages?",
             "Kling's launch post lists seven: Simplified Chinese, Traditional Chinese, English, Japanese, Korean, Spanish and Portuguese, with up to 2,000 characters in one image. "
             "You can specify the headline, subtitle, small print, font and position in the prompt. Results depend on language, font, text density and layout, so proofread names, numbers, punctuation and small print after generation. Do not promise error-free long passages."),
            ("How do I generate an e-commerce detail page?",
             "Call POST /kling/long-image-generation/kling-4.0 with settings.skill set to ecommerce and 1 to 3 product images (type=refer_image). "
             "length can be short (about 2 to 5 content sections), medium (default, about 6 to 10) or long (about 11 to 18), and resolution is 1k or 2k. "
             "Each call returns one complete long image, not slices, HTML or an editable design file."),
            ("How do I generate a web page design?",
             "Use the same long-image endpoint with settings.skill set to webpage. You can add one style_refer_image and one subject_refer_image, or send a prompt only. "
             "Web design does not support length or the standard n, series_amount and aspect_ratio, and each call returns one image, not page code."),
            ("How do I get the result, and how long do the links last?",
             "A successful submission returns data.id. Query it with GET /kling/tasks?task_ids=..., or set options.external_task_id and query by external_task_ids, or set a callback_url to receive status changes. "
             "When status is succeeded, read data[].outputs[].url; a watermark_url is added if you turned the watermark on. Links expire, so download and store the files promptly. Task queries are free."),
            ("How is series mode with auto billed? Are failures charged?",
             "With auto, 10 images are reserved first and the task settles on the actual count. Reference images and subjects are billed too. "
             "Failed tasks are not billed, and a long-image request with unsupported parameters returns 400 and is not charged."),
            ("Can Kling Image 4.0 do pixel-exact inpainting or layer editing?",
             "The API reference has no mask, inpainting or object-selection parameters. Reference-based generation re-creates the picture from your prompt and does not guarantee a pixel-exact edit of the original. "
             "Text editing and layer splitting exist in Kling's Creative Studio app, not as editable files from the API."),
            ("Can I use the images commercially?",
             "Usage rights and content policy follow Kuaishou Kling's official terms. Make sure you have the rights to any product photos, portraits or other reference material you upload. "
             "Prices, specifications and brand claims on a generated detail page must be checked by you; do not treat generated text as fact."),
            ("Can I get an invoice from AnyAIGC?",
             "Yes. You can issue invoices yourself in the console, for the amount you actually topped up."),
            ("Which payment methods are supported?",
             "You can top up with WeChat Pay, Alipay, USDT or a credit card. Your balance is in USD and works across every model on the platform. Invoices can be issued in the console for the amount you topped up."),
            ("Is there free trial credit for new users?",
             "Yes. New accounts get 5 million tokens of trial credit, so you can test before deciding to top up. Top-ups start at $1."),
            ("Can I get a refund on my balance?",
             "Yes. Unused balance can be refunded with no fee. Contact support to start a refund."),
            ("Are these the real models? Is my data safe?",
             "Requests go to official model channels, never cheaper or reverse-engineered substitutes. Unless the law requires it, we do not persistently store your prompts or outputs or use them for training, and the console shows the cost of every request."),
        ],
        final_h2="Start using Kling Image 4.0",
        final_p="Sign up and get 5M trial tokens.",
        links=[("All Kling models", "/en/models/kling"), ("All model guides", "/en/models/"),
               ("Model catalog", PRICING), ("Image generation API comparison", "/en/image-api")],
        nav=["Models", "Model catalog", "Pricing", "Enterprise", "API docs"],
        foot_brand="API access to 300+ models through one Base URL and one API key.",
        foot=[("Product", [("Model guides", "/en/models/"), ("Model catalog", PRICING), ("Console", CONSOLE)]),
              ("Resources", [("API docs ↗", DOC), ("Kling Image 4.0 user manual ↗", OFFICIAL), ("Contact us", SUPPORT)]),
              ("Legal", [("Privacy", "/en/privacy"), ("Terms", "/en/terms")])],
        legal=("© 2026 AnyAIGC. Kling is a trademark of Kuaishou. Sample images come from Kling's official user manual and "
               "website and belong to their rights holders. AnyAIGC is an independent API provider and is not affiliated "
               "with Kuaishou Kling. Commercial use follows Kling's official terms."),
        crumbs=["Home", "Model guides", "Kling", "Kling Image 4.0"],
        fam_name="Kling Image 4.0",
        fam_sub="Native 8K · image sets and long images",
        hub_desc="Kling's next-generation image model: native 8K, multi-reference, image sets and e-commerce long images",
        hub_tags=["Image", "Native 8K", "Image sets", "E-commerce long image"],
        hub_price=f"from ${P2K} / image",
        hero_note='Sample images come from the <a href="{OFFICIAL}" target="_blank" rel="noopener">Kling user manual</a> and belong to their rights holders.',
        ex_kicker="OFFICIAL EXAMPLES",
        ex_h2="What it looks like: official examples",
        ex_p="Official Kling examples with the original prompts and reference images, so you can judge text, character consistency and long-image results yourself.",
        ex_prompt_label="OFFICIAL EXAMPLE PROMPT",
        scroll_hint="Result (scrollable)",
        img_alt_prefix="Kling official example: ",
        spec_title="",
    )
