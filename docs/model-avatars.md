# 同场竞速里的模型角色

打开[模型年榜](https://ai-stack.site/models/?board=arena&period=year&year=2026#rank-movement)，所有角色共用一片星云。默认从第一期播起。点一下角色，动画会停在这一期，旁边显示完整型号、分数和原榜名次。点立绘能重放动作。想一直跟着某一系列，就在「选角色」里选它，其他对手照常参赛。使用「筛选」可以对比指定的系列或版本。

![在 Arena 对话偏好年榜打开角色选择，按系列看技能和型号数量](./assets/design-qa/model-cast.webp)

## 中文社区怎样画这些模型

2026 年 12 月 30 日查阅中文社区条目、创作者发表记录和角色图鉴。下表区分社区意象与本站演出设计。多个图鉴可能引用同一套立绘，转载次数无法证明存在统一设定。

| 系列 | 社区条目中的意象 | 本站角色与动作 |
| --- | --- | --- |
| [DeepSeek](https://zh.moegirl.org.cn/DeepSeek娘) | 小鲸鱼、蓝白配色、鳍和尾巴 | 鲸尾发饰与海浪长发，跃起时水花分三层散开 |
| [GLM](https://zh.moegirl.org.cn/GLM娘) | 黑狐、阔耳、冷色挑染 | 黑衣书生带狐尾，翻书后留下一道蓝色残影 |
| [Gemini](https://zh.moegirl.org.cn/Gemini娘) | 猫耳、“哈基米”的谐音 | 蓝紫猫耳和双马尾，两颗星在身边交错 |
| [Claude](https://zh.moegirl.org.cn/Claude娘) | 暖橙和花朵 | 赤褐长发、象牙白长裙，书页翻飞 |
| [千问](https://zh.moegirl.org.cn/千问大小姐) | 蓝紫色、折扇 | 蓝发汉服，折扇逐根展开 |
| [Kimi](https://zh.moegirl.org.cn/Kimi娘) | 黑白色、月亮和音乐 | 白发与星夜披风，月轮在手边翻转 |
| [MiniMax](https://zh.moegirl.org.cn/MiniMax娘) | 红色小章鱼 | 珊瑚色触须卷发，泡泡向四周散开 |
| [ChatGPT](https://zh.moegirl.org.cn/ChatGPT娘) | 绿发、银白发和龙等多种设定 | 银白头发、紫眼和卷角。抱臂鼓腮，呼出一小团龙息 |
| [Grok](https://zh.moegirl.org.cn/Grok娘) | 虚拟伙伴和民间拟人有多种画法 | 金发黑裙与战斧，斧光交叉 |
| [豆包](https://zh.moegirl.org.cn/豆包) | 短发看板娘 | 黑色短发、白毛衣，挥手时围巾拖出两道红光 |
| [海螺](https://zh.moegirl.org.cn/海螺AI娘) | 条目指向 MiniMax 娘 | 保留珊瑚红触须卷发，手持金色海螺，周围涌起气泡 |
| [文心](https://zh.moegirl.org.cn/文心娘) | 知识、蓝白色和古典中式服饰 | 蓝衣学者摊开一册书，书页泛光 |

[《大 AI 和小 AI 们》](https://www.bilibili.com/video/BV1tE9XBbErS/)将多个模型放在同一个作品中。[AI 娘素材档案](https://github.com/shuaizenge/ai-girls)和[AI Girls Atlas](https://github.com/HABAI182/ai-girls-atlas)给出了作者、版本及资料来源。[甶丶的独立角色图鉴](https://github.com/fuzhu-ai-chan/ai-chan-designs)还收录了 MiMo 的兔子和 FLUX 的鹿角等个人创作。

其中 GPT 的抱臂表情和主角服装参考了项目提供的两张设定图。没有找到稳定社区设定的系列，采用本站的原创造型。例如 Ling、Ring、Ming 的发饰形似触角，分别搭配青叶、金环和八音盒。书生浦语拿毛笔，InternVL 戴单片镜、举望远镜。QwQ 拨动算盘，MiniCPM 发射一枚小火箭，CogVLM 的齿轮随角色旋转。

## 动作背后的数据

- 年内首次观测到某型号时，角色从光门跃出。第一次快照只当作基准。仅改变大小写、空白或常见分隔符不会再触发出生。版本接力根据明确的版本号和先后出现顺序选取前一棒，两个型号各有自己的分数线。
- 同场两款型号在相隔不超过 45 天的相邻两期都有成绩，原先落后的一方名次上升、分数反超对手，才会演出反超。同分不算，争夺第三名也能触发。卫冕要求连续拿到原榜第 1。新纪录要求严格优于此前的年内最佳，错误率按越低越好计算。
- 首轮自动回放会按日期走完全部可用观测期。2026 年 Arena 首轮把 2 月 17 日、19 日两次反超放在一起，另选取卫冕、接力、产品发布和新功能等片段。到达最新一期后，队形保持 12 秒，星云和角色小动作继续。下一轮轮换演出。页面不可见或移出视口时绘制暂停。
- 点「打 call」可让角色起跳。附近至多三位角色依次闪避、格挡或回应。这些是舞台动作。次数按型号留在本机。登录 GitHub 给[系列条目](https://github.com/g5n-dev/ai-stack/issues/684)点 ❤️ 则按账号记录，可撤回。两种互动都不会改变排名。

## 如何回到同一条记录

在「关键事件」中点一条有出处的记录，复制地址就能分享当时的画面。[2 月 24 日开放的三款千问 3.5 权重](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=Qwen&chapter=power&event=2026-02-24.open.Qwen3.5#rank-movement)链接到项目公告。[2 月 11 日关于 GLM-5 的报道](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=GLM&chapter=report&event=2026-02-11.report.GLM-5#rank-movement)链接到站内文章。两者都可以点事件卡上的头像重演，原文入口会标明是哪种来源。

## 新功能怎样演

公告日期、原文链接和适用范围保存在[采集记录](../data/model-events/feed.json)与[人工核验表](../data/model-events/2026.json)中。同一期可以关联多条不同来源的公告。没有同日成绩时，卡片保留公告日期，时间轴对准随后的一期。下面几条可以直接打开。

| 公告 | 演出 | 读数时要留意 |
| --- | --- | --- |
| [2 月 9 日 · Kimi Agent Swarm](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=Kimi&chapter=feature&event=2026-02-09.swarm#rank-movement) | 三个小分身散开处理任务，再带着光点汇合 | 分身不占榜单名额 |
| [6 月 11 日 · Codex 额度重置](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=GPT&chapter=feature&event=2026-06-11.reset#rank-movement) | 充能环重新亮起 | 面向符合条件的 Plus、Pro 用户，需看公告适用范围 |
| [6 月 23 日 · 豆包视觉](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=Seed&chapter=feature&event=2026-06-23.vision#rank-movement) | 镜头对焦，扫描光上下扫过 | 事件属于 Seed 2.1。榜单日期是 6 月 25 日 |
| [7 月 6 日 · OmniVoice 0.2.0](https://ai-stack.site/models/?board=tts-zh&period=year&year=2026&watch=OmniVoice&chapter=feature&event=2026-07-06.fade#rank-movement) | 金色波峰扫过羽翼，尾音化作星点 | 可调整音频的淡入淡出和静音时长 |
| [7 月 16 日 · OmniVoice 0.2.1](https://ai-stack.site/models/?board=tts-zh&period=year&year=2026&watch=OmniVoice&chapter=feature&event=2026-07-16.pronounce#rank-movement) | 金额符号和数字依次跳起，落回声波 | 金额用来示范数字的读法，与榜单分数和报价无关 |
| [8 月 10 日 · IndexTTS-2.5](https://ai-stack.site/models/?board=tts-zh&period=year&year=2026&watch=IndexTTS&chapter=feature&event=2026-08-10.tempo#rank-movement) | 节拍器越摆越快，波形向中间收紧 | 朗读时长可调到原来的 0.5 至 2 倍 |
| [9 月 21 日 · 千问实时语音](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=Qwen&chapter=feature&event=2026-09-21.voice#rank-movement) | 一圈声波跟着角色起伏 | 仅演示功能，页面不会启用麦克风 |
| [11 月 23 日 · GLM 运行中引导](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=GLM&chapter=feature&event=2026-11-23.steer#rank-movement) | 接到新要求后，光点在半途改道 | 任务可追加要求，动效不会改变原榜名次 |
| [12 月 14 日 · DeepSeek Computer Use](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=DeepSeek&chapter=feature&event=2026-12-14.guide#rank-movement) 和 [ChatGPT Skydive](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=GPT&chapter=feature&event=2026-12-14.guide#rank-movement) | 小窗口展开，指针移动并点亮目标 | 两条原文各有自己的链接，均对应 12 月 15 日的快照 |

语音合成榜的第一期快照在 12 月 29 日。7 月和 8 月的三次更新都与它对照。选「功能」之后，几轮回放会轮流展示同一期的不同公告。点卡片可以查原文。金色羽翼是 OmniVoice，粉色耳机是 IndexTTS。

## 哪些变化算退场

| 生效日期 | 演示 | 公告与范围 |
| --- | --- | --- |
| 2026-02-13 | 电光淡出 | [GPT-4o 从 ChatGPT 常规对话退场](https://help.openai.com/en/articles/20001051-retiring-gpt-4o-and-other-chatgpt-models)。部分工作区的自定义 GPT 有过渡期。 |
| 2026-02-17 | 核心熄灭，化成星尘 | [OpenAI API 关闭 chatgpt-4o-latest 别名](https://developers.openai.com/api/docs/deprecations/)。这条日期只用于相应别名。 |
| 2026-02-19、04-20、06-15、08-05、11-30 | 核心熄灭 | [Claude API 退役表](https://platform.claude.com/docs/en/about-claude/model-deprecations)。分别对应 3.7 Sonnet、3 Haiku、Opus 4 和 Sonnet 4、Opus 4.1、Sonnet 4.5。只匹配有明确版本日期的型号。 |
| 2026-12-15 | 服务交接 | [Gemini API 的 Argon 路由调整](https://ai.google.dev/gemini-api/docs/deprecations)。原项目请求转向 Carbon，新项目无法再调用 Argon。 |

这些是人工核对过的案例，未覆盖全部厂商。若榜上仍保留已退役版本的历史分数，依然展示原始名次。对比[GPT-4o 的两次变化](https://ai-stack.site/models/?board=arena&period=year&year=2026&track=chatgpt-4o-latest#rank-movement)，可以分别从「关键事件」选择产品退场与接口关闭。

## 立绘与维护

八张[透明图集](../blog/assets/pilots/)用图像生成工具制作。六张收录 54 个基础造型，两张收录 21 个表情与动作。每个格子有 152 像素的原图，构建时另生成 64 像素版本。观赛时按需加载小图，特写与图鉴共用已下载的图集。加载失败时尝试另一个尺寸，成绩和日期仍可读。

[系列识别](../blog/static/js/model-family.js)与服装分开维护。已登记、还没独立立绘的新系列先共用一套按系列名固定分配的造型。未知型号单列，避免不同团队的模型误接棒。新增图集不要改变前六张的顺序，其中第 5、6 张专供表情和技能。

[角色映射](../blog/static/js/model-racers.js)按需解码图集。[事件计算](../blog/static/js/model-moments.js)与[动作绘制](../blog/static/js/pilot-actions.js)分别维护。增加服务事件前先核对厂商、具体服务、型号、限定条件和生效日，保留官方链接。尚未公布的关闭日期、榜单缺测和跌出前排均不会触发熄灭。
