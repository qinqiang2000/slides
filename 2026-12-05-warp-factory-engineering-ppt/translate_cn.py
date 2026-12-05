#!/usr/bin/env python3
import base64, concurrent.futures, io, json, os, shutil, time, urllib.request
from PIL import Image

d = json.load(open(os.path.expanduser('~/.claude.json')))
key = d['mcpServers']['gen-image']['env']['IMAGE_API_KEY']
base_url = "https://apse-sg-kiro.piaozone.net/agy/v1beta/models/gemini-3.1-flash-image:generateContent"

src_dir = os.path.dirname(os.path.abspath(__file__))
cn_dir = os.path.join(src_dir, "cn")
os.makedirs(cn_dir, exist_ok=True)

PROMPTS = {
    "01_self-improving-software-factories-title.png": "Edit this exact presentation slide: replace ONLY the large blue title text 'Self-Improving Software Factories: The New Open Source Model' with Simplified Chinese '自进化软件工厂：新的开源模式' in the exact same position, left-aligned layout, bold royal blue sans-serif font, and size. Keep the subtle light gray grid background, bottom-left 'Zach Lloyd — Warp / AI Engineer World’s Fair 2026', and bottom-right Warp logo 100% identical.",
    "02_zach-lloyd-bio.png": "Edit this presentation slide: translate the bio text to Simplified Chinese while keeping 'Zach Lloyd', 'Google', 'GDocs', 'Warp', the portrait photo, and clean white layout identical: 'Principal engineer at Google, lead on GDocs' -> 'Google 首席工程师，GDocs 技术负责人'; '20 years of engineering' -> '20 年软件工程经验'; 'Founder of Warp' -> 'Warp 创始人'.",
    "03_about-warp.png": "Edit this presentation slide: translate ONLY the left-side text to Simplified Chinese while keeping the right-side dark Warp IDE screenshot 100% untouched: 'About Warp' -> '关于 Warp'; 'Open Source ADE' -> '开源 ADE'; '62K stars' -> '62K Star'; '800k+ active devs' -> '80万+ 活跃开发者'; 'From the terminal to the cloud' -> '从终端延伸至云端'.",
    "04_thesis-factory-engineering.png": "Edit this presentation slide: translate the text to Simplified Chinese while keeping the exact royal blue background and clean typography: 'Thesis:' -> '核心论点：'; 'Software engineering will become factory engineering.' -> '软件工程正在演变为工厂工程。'.",
    "05_evolution-of-agentic-development.png": "Edit this presentation slide: translate the title and timeline labels to Simplified Chinese, keeping 'Chat', 'AI', 'Autocomplete', 'Agent', 'TODAY' badge, and diagram identical: 'The evolution of agentic development' -> 'Agentic 开发的演进历程'; 'Chat AI' -> 'Chat AI'; 'Autocomplete' -> '代码自动补全'; 'Interactive Agents' -> '交互式 Agent'; 'Automated Agents' -> '自动化 Agent'.",
    "06_building-with-agents.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Agent' in English and the clean white layout identical: 'How many of you are building with agents?' -> '在座有多少人正在使用 Agent 进行开发？'.",
    "07_running-multiple-agents.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Agent' in English and the clean white layout identical: 'How many of you are running multiple agents simultaneously?' -> '有多少人正在同时并行运行多个 Agent？'.",
    "08_running-agents-in-cloud.png": "Edit this presentation slide: replace the English question 'How many of you are running agents in the cloud?' completely with Simplified Chinese '有多少人正在云端运行 Agent？' (do NOT keep the English text above it), keeping 'Agent' in English and the clean white layout identical.",
    "09_automating-whole-lifecycle.png": "Edit this presentation slide: translate the question to Simplified Chinese while keeping the bottom pipeline diagram ('Triage -> Spec -> Implement -> Review -> Ship') and technical terms in English: 'How many of you are automating the whole software lifecycle?' -> '有多少人正在自动化整个软件生命周期？'.",
    "10_cloud-software-factory-loop.png": "Edit this presentation slide: translate the diagram labels to Simplified Chinese while keeping core technical terms ('bug', 'Triage', 'Spec', 'Review', 'Implement', 'Verify', 'Ship', 'Monitor') and the circular diagram style identical: 'New product idea or bug reported' -> '新产品构想或 Bug 上报'; 'A cloud software factory' -> '云端软件工厂'; 'Reviewing the spec' -> '评审 Spec'; 'Reviewing the code' -> '评审代码'; 'Reviewing the product' -> '验收产品'.",
    "11_what-about-open-source.png": "Edit this presentation slide: translate to Simplified Chinese keeping the pure black background and white typography identical: 'What about Open Source?' -> '那么，开源项目呢？'.",
    "12_warp-contributions-dashboard.png": "COPY_ONLY",
    "13_why-open-source.png": "Edit this presentation slide: translate to Simplified Chinese keeping the pure black background and white typography identical: 'Why Open Source?' -> '为什么要做开源？'.",
    "14_cost-to-build-over-time.png": "Edit this presentation slide: translate the title and axis labels to Simplified Chinese keeping the blue curve chart identical: 'Cost to build:' -> '软件构建成本：'; 'COST' -> '成本'; 'TIME' -> '时间'.",
    "15_time-to-clone-samedev.png": "Edit this presentation slide: translate ONLY the top-left title 'Time to clone:' to '克隆所需时间：', keeping 'Same.dev' and the dark product UI screenshot below 100% untouched.",
    "16_software-business-when-free-to-build.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'How do you build a software business when it’s free to build software?' -> '当构建软件近乎零成本时，如何打造一家软件公司？'.",
    "17_tip-1-patent-your-code.png": "Edit this presentation slide: translate to Simplified Chinese keeping the pure black background and typography identical: 'Tip 1: Patent your code.' -> '秘诀 1：给你的代码申请专利。'.",
    "18_you-need-a-great-product.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'You need a great product...' -> '你需要一款出色的产品……'.",
    "19_great-product-is-not-enough.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'You need a great product...' -> '你需要一款出色的产品……'; 'but a great product is not enough.' -> '但仅有好产品还远远不够。'.",
    "20_advantage-beyond-product.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'You need an advantage beyond the product.' -> '你需要产品之外的壁垒优势。'; 'Distribution -> Ecosystem -> Community ->' -> '分发渠道 -> 生态系统 -> 开发者社区 ->'; 'Brand -> Data -> Capital' -> '品牌口碑 -> 数据壁垒 -> 资本实力'.",
    "21_startups-lack-advantages.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'Startups don’t have most of these advantages.' -> '初创公司往往不具备上述大多数优势。'.",
    "22_startups-can-break-through.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'But startups can still break through.' -> '但初创公司依然能够实现突围。'.",
    "23_building-in-the-open.png": "Edit this presentation slide: translate ONLY the left-side title and 4 bullet points to Simplified Chinese while keeping the right-side social media/GitHub testimonial cards and '62K STARS ON GITHUB' 100% untouched: 'Building in the open:' -> '公开构建（Building in the open）：'; '1. Helps build ecosystem' -> '1. 助力构建生态系统'; '2. Garners developer love' -> '2. 赢得开发者喜爱'; '3. Burnishes brand' -> '3. 擦亮技术品牌'; '4. Creates community' -> '4. 凝聚活跃社区'.",
    "24_isnt-open-source-a-pain.png": "Edit this presentation slide: translate to Simplified Chinese keeping the pure black background and typography identical: 'But isn’t open source a pain?' -> '但维护开源项目难道不痛苦吗？'.",
    "25_managing-open-source-work.png": "Edit this presentation slide: translate ONLY the top-left title 'Managing open source can be a lot of work.' to '管理开源项目往往工作量巨大。', keeping the dark notification cards ('CodeHub Release Pipeline #482 FAILED', 'Messages Oliver', 'Error rate increased 840%', 'Everything is broken SOS!!!') 100% untouched.",
    "26_noisy-issues-sloppy-prs.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Issue', 'PR', 'Code Review' in English and the clean white layout identical: 'Noisy issues' -> '嘈杂低质的 Issue'; 'Sloppy PRs' -> '敷衍粗糙的 PR'; 'Code review hell' -> '无休止的 Code Review 地狱'.",
    "27_software-factory-is-solution.png": "Edit this presentation slide: translate ONLY the top-left title 'Building a software factory is the solution.' to '构建软件工厂正是破局之道。', keeping the right-side Kanban UI screenshot 100% untouched.",
    "28_components-of-software-factory.png": "Edit this presentation slide: translate the title and 4 pillar labels to Simplified Chinese keeping 'Context + Skills', 'Human in the loop' clear and the icons/layout identical: 'The components of an effective software factory:' -> '高效软件工厂的四大核心组件：'; 'Automation' -> '全流程自动化'; 'Context + Skills' -> 'Context + Skills'; 'Human in the loop' -> '人在回路（Human in the loop）'; 'Self-improvement' -> '自我迭代进化'.",
    "29_contributors-and-maintainers.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Agent' in English and the clean white layout identical: 'If you do it right...' -> '如果方法得当……'; 'Agents help:' -> 'Agent 能助力：'; 'Contributors Contribute' -> '贡献者（Contributors）更顺畅地贡献'; 'Maintainers Maintain' -> '维护者（Maintainers）更高效地维护'.",
    "30_every-project-benefits-from-factory.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'There’s nothing special about open source here.' -> '这一点并非开源项目所独有。'; 'Every sizable project can benefit from a factory.' -> '任何具一定规模的软件项目都能受益于软件工厂。'.",
    "31_lets-tour-the-factory-floor.png": "Edit this presentation slide: translate to Simplified Chinese keeping the pure black background and typography identical: 'Let’s tour the factory floor:' -> '让我们走进软件工厂车间一探究竟：'.",
    "32_factory-floor-architecture-diagram.png": "Edit this presentation slide: translate the flowchart node labels to Simplified Chinese while keeping core technical terms ('Issue', 'Triage', 'Spec', 'Review', 'CI/CD', 'Agent') and the exact blue/white flowchart boxes and arrows identical: 'New task or issue' -> '新任务或 Issue'; 'Triage agent runs' -> 'Triage Agent 运行'; 'Triage agent classifies' -> 'Triage Agent 分类'; 'Needs spec?' -> '需要 Spec？'; 'Spec agent runs' -> 'Spec Agent 运行'; 'Needs human clarification?' -> '需要人工澄清？'; 'Human provides input' -> '人工补充输入'; 'Implementation agent runs' -> '实现 Agent 运行'; 'Code review agent runs' -> 'Code Review Agent 运行'; 'Human reviews code' -> '人工 Review 代码'; 'Approved' -> '通过'; 'Verification agent runs' -> 'Verification Agent 运行'; 'Human reviews code and verification output' -> '人工审阅代码与验证结果'; 'Wait for human' -> '等待人工处理'; 'Park issue for now' -> '暂存挂起 Issue'; 'Factory loop continues' -> '工厂闭环继续'; 'Create issue' -> '创建 Issue'; 'Monitoring agent runs' -> '监控 Agent 运行'; 'CI/CD' -> 'CI/CD'; 'Continue monitoring' -> '持续监控'.",
    "33_1-inputs.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Inputs', 'Slack / Teams', 'Terminal / IDE', and the icons/layout identical: '1. Inputs' -> '1. 输入源（Inputs）'; 'Task trackers' -> '任务追踪系统'; 'Slack / Teams' -> 'Slack / Teams'; 'Terminal / IDE' -> 'Terminal / IDE'.",
    "34_2-triage.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Triage', 'Issue', 'Implement', 'Product specs / Tech specs' in English and the layout identical: '2. Triage' -> '2. 任务分诊（Triage）'; 'If issue is easy -> Implement' -> '若 Issue 简单 -> 直接 Implement'; 'If issue is hard -> Product specs / Tech specs' -> '若 Issue 复杂 -> 输出 Product Spec / Tech Spec'.",
    "35_3-specs.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Specs', 'Product spec', 'Tech spec' in English and the layout identical: '3. Specs' -> '3. 规格定义（Specs）'; 'Product spec: What are the product behaviors and invariants.' -> 'Product Spec：明确产品行为边界与不变量。'; 'Tech spec: What’s the architecture and code shape.' -> 'Tech Spec：明确系统架构与代码形态。'.",
    "36_4-implementation.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Implementation', 'Coding agent', 'diff' in English and the layout identical: '4. Implementation' -> '4. 代码实现（Implementation）'; 'Coding agent runs in the cloud and makes a diff.' -> 'Coding Agent 在云端运行并生成代码 Diff。'.",
    "37_5-review.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Review', 'Agentic code review', 'Human code review' clear and the layout identical: '5. Review' -> '5. 代码评审（Review）'; 'Agentic code review' -> 'Agentic Code Review（AI 自动评审）'; '[Optional] Human code review' -> '[可选] 人工 Code Review'.",
    "38_6-verification.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Verification', 'computer use' in English and the layout identical: '6. Verification' -> '6. 端到端验证（Verification）'; 'Use computer use to verify changes from the user perspective.' -> '利用 Computer Use 从真实用户视角验证功能变更。'.",
    "39_7-ci-cd.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'CI/CD' in English and the layout identical: '7. CI/CD' -> '7. 持续集成与交付（CI/CD）'; 'It might sound obvious, but still use CI/CD!!' -> '听起来显而易见，但务必继续用好 CI/CD！！'.",
    "40_8-monitoring.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Monitoring', 'Agent', 'Server error' clear and the layout identical: '8. Monitoring' -> '8. 线上监控（Monitoring）'; 'Create agents to respond to production events.' -> '构建 Agent 自动响应生产环境事件。'; 'e.g. Server error -> automated fix' -> '例如：Server Error -> 自动生成修复方案'.",
    "41_you-could-try-to-build-this.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'You could try to build this...' -> '你可以尝试自己搭建这套体系……'.",
    "42_factory-requirements-checklist.png": "Edit this presentation slide: translate the checklist items across all 4 columns to Simplified Chinese while keeping core engineering terms ('Slack', 'GitHub', 'Agent', 'CI', 'IDE', 'Webhook', 'API', 'Audit trail', 'RBAC', 'Token', 'Cost', 'Sandbox', 'Skill', 'RAG', 'Sub-agent', 'MCP', 'SDK', 'Prompt') in English and preserving the exact 4-column layout.",
    "43_the-factory-primitives.png": "Edit this presentation slide: translate ONLY the top-left title 'The factory primitives:' to '软件工厂的核心原语：', keeping the right-side product UI/architecture screenshots 100% untouched.",
    "44_measure-factory-efficiency.png": "Edit this presentation slide: translate to Simplified Chinese keeping 'Token' and the clean white layout identical: 'You need to measure and improve.' -> '你需要持续度量并优化效率。'; 'Factory efficiency =' -> '工厂效率 ='; 'Software shipped' -> '有效交付的软件产出'; '(token cost + human cost)' -> '（Token 成本 + 人力成本）'.",
    "45_inner-and-outer-improvement-loops.png": "Edit this presentation slide: translate the title and loop diagram labels to Simplified Chinese while keeping 'Triage agent', 'Issue', 'Skill', 'SKILL.md', 'PR' in English and the exact diagram layout identical: 'And you need loops for improving this system.' -> '并且你需要构建持续改进这一系统的双闭环。'; 'Inner loop' -> '内循环（Inner Loop）'; 'Outer loop' -> '外循环（Outer Loop）'; 'New issues get created' -> '新 Issue 创建'; 'Triage agent classifies issues' -> 'Triage Agent 对 Issue 分类'; 'Skill updater reviews comments' -> 'Skill 更新器审阅评论反馈'; 'Agent PRs improvements to skills' -> 'Agent 提交 PR 优化 Skill'.",
    "46_building-thing-that-builds-product.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'You won’t be building the product.' -> '你将不再直接编写产品本身。'; 'You’ll be building the thing that builds the product.' -> '你将构建的是“制造产品的工厂”。'.",
    "47_is-this-a-bummer-q.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'Is this a bummer?' -> '这听起来让人失落吗？'.",
    "48_is-this-a-bummer-code-less-ship-more.png": "Edit this presentation slide: translate to Simplified Chinese keeping the clean white layout identical: 'Is this a bummer?' -> '这听起来让人失落吗？'; 'You’ll code less, but you’ll ship more.' -> '你亲手写的代码会变少，但你交付的成果会更多。'.",
    "49_we-are-all-becoming-factory-engineers.png": "Edit this presentation slide: translate to Simplified Chinese keeping the pure royal blue background and white typography identical: 'We are all becoming factory engineers.' -> '我们所有人，都在成为工厂工程师。'.",
    "50_questions-cloud-factory-demo.png": "Edit this presentation slide: translate ONLY the text on the left side to Simplified Chinese while keeping the large blue QR code on the right 100% untouched: 'Questions?' -> '提问与交流（Questions?）'; 'Cloud Factory Demo' -> 'Cloud Factory Demo（云端工厂示例）'; 'This repository is the canonical source for a simple cloud factory: a set of agent skills and GitHub Actions workflows for moving work from an incoming issue to a verified change.' -> '本仓库是一个精简版云端软件工厂的标准示例：包含一组 Agent Skills 与 GitHub Actions 工作流，实现从 Issue 接入到代码验证交付的自动化流转。'.",
}

def process_slide(fn):
    src_path = os.path.join(src_dir, fn)
    dst_path = os.path.join(cn_dir, fn)
    if os.path.exists(dst_path) and os.path.getsize(dst_path) > 10000:
        return (fn, "SKIP_EXISTS")
    prompt = PROMPTS[fn]
    if prompt == "COPY_ONLY":
        shutil.copy2(src_path, dst_path)
        return (fn, "COPIED_UI")
    with open(src_path, "rb") as f:
        b64_in = base64.b64encode(f.read()).decode()
    payload = {
        "contents": [{
            "role": "user",
            "parts": [
                {"text": prompt + " Maintain exact 16:9 aspect ratio, exact colors, background texture, fonts, and layout."},
                {"inline_data": {"mime_type": "image/png", "data": b64_in}}
            ]
        }],
        "generationConfig": {"responseModalities": ["IMAGE"]}
    }
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                base_url,
                data=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json", "x-goog-api-key": key}
            )
            with urllib.request.urlopen(req, timeout=120) as resp:
                res = json.loads(resp.read().decode())
                parts = res.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                for p in parts:
                    idata = p.get("inlineData") or p.get("inline_data")
                    if idata and idata.get("data"):
                        raw_bytes = base64.b64decode(idata["data"])
                        im = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
                        if im.size != (1440, 810):
                            im = im.resize((1440, 810), Image.Resampling.LANCZOS)
                        im.save(dst_path, format="PNG", optimize=True)
                        return (fn, f"OK (attempt {attempt+1})")
                return (fn, "ERR_NO_IMAGE_IN_RESP")
        except Exception as e:
            err_msg = str(e)
            if hasattr(e, 'read'):
                err_msg += " " + e.read().decode()[:160]
            if "429" in err_msg and "reset after" in err_msg:
                return (fn, f"QUOTA_EXHAUSTED: {err_msg[:140]}")
            if attempt < 2:
                time.sleep(3 * (attempt + 1))
            else:
                return (fn, f"FAIL: {err_msg[:180]}")

if __name__ == "__main__":
    files = sorted(f for f in os.listdir(src_dir) if f.endswith('.png'))
    print(f"Resuming {len(files)} slides with concurrency=2...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        futures = {ex.submit(process_slide, fn): fn for fn in files}
        for fut in concurrent.futures.as_completed(futures):
            fn, status = fut.result()
            print(f"  {fn}: {status}", flush=True)
