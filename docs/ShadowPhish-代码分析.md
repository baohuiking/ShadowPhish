# ShadowPhish 代码分析报告

> 分析对象：`ShadowPhish - APT Awareness Toolkit` v1.0（Joas A Santos）
> 本地仓库：`D:\卢宝辉-网络安全\钓鱼邮件\ShadowPhish`（origin: github.com/CyberSecurityUP/ShadowPhish）
> 分析范围：main.py、backend（EN/PTBR 双份）、frontend、fake-recaptcha、i18n、docs
> 代码规模：约 4600 行（后端单文件 1844 / 1858 行，占 80%）

---

## 一、项目定位

这是一个**安全意识教学 / 红队演练的 GUI 演示外壳**，不是武器化工具链。

判定依据：

- 所有载荷都是教科书级明文实现（裸 `socket + dup2 + execl("/bin/sh")` 反向 shell、无编码无免杀无反沙箱）；
- 无凭据回传通道、无持久化管理、无任务调度，C2 只是"一个能敲命令的终端"；
- APT 攻击链模块（`generate_apt_chain`）只是把一个硬编码的字符串数组用 `→` 拼起来显示，**没有任何可执行逻辑**，本质是 TTP 教学卡片；
- 勒索"模拟器"用的是 RC4/XOR 这种对称流密码，且密钥由用户明文输入并写进 C 源码。

价值在于**把攻击链的每一步做成可点击、可产出的可视化演示**，适合课堂/内训；不适合当作真实的钓鱼演练平台——它缺了演练最核心的一环：**效果度量**（点开率、凭据提交率、上报率、部门维度统计）。README 的 Future Work 里作者自己也把"报告系统""演练评分"列为待办。

---

## 二、架构与进程模型

```
main.py (24行)
  └─ SplashInicial        frontend/splash_lang.py   自绘启动动画
      └─ LanguageSelector frontend/lang_selector.py 选择 EN / PT-BR
          └─ subprocess.Popen([sys.executable, backend/ShadowPhish-XX.py])
                                    └─ 父进程 quit()
              └─ DarkThemeApp(QMainWindow)
                    └─ create_tabs() 一个方法里建完 10 个标签页（约 460 行）
                    └─ 39 个业务方法，全部写在这一个类里
```

三个结构性问题：

1. **双份后端文件**。`ShadowPhish-EN.py` 与 `ShadowPhish-PTBR.py` 不是"一份代码 + 语言包"，而是整份代码复制两份。去除数字后 diff 仍有约 1150 行差异，且已出现功能漂移（例如 EN 版缺 HTML Smuggling 标签页的正确插入位置，PT-BR 版有；两版标签页顺序不一致）。任何修复都要改两遍，是长期维护的最大负担。
2. **i18n 机制是死的**。`i18n/en.json`、`i18n/pt-br.json` 共 96 条翻译，**没有任何代码读取它们**。类里定义了 `self.translations`、`self.tr()`，但全项目 grep 下来只有定义、零处调用。`tr()` 的返回值从未被用于任何控件文本。
3. **跨进程 + 无日志**。后端以独立子进程启动，父进程随即 `quit()`。后果：后端异常与 traceback 无处可见（stdout/stderr 未重定向到文件），用户只会看到窗口消失；也无法在运行时切换语言。

---

## 三、致命缺陷（P0，功能必然不可用）

| # | 位置 | 问题 | 后果 |
|---|------|------|------|
| 1 | `EN:906` `base_path = ".fake-recaptcha"` | 代码找 `.fake-recaptcha`（带点），仓库里实际目录是 `fake-recaptcha`（无点） | 伪 reCAPTCHA 模块 100% 报"Files not found"，且 PHP 服务器不会启动 |
| 2 | `EN:859` `os.path.join(".sites", site_name)` | `.sites/` 目录**未随仓库分发**（README 说来自 Zphisher，需自备），且用的是相对路径 | 32 个钓鱼站点模板全部无法启动，是本项目最主打的功能 |
| 3 | `EN:757` + `EN:765` | 用 `zlib.compress()` 压缩（zlib 格式，带 `0x78 0x9c` 头），却用 .NET `DeflateStream` 解压（期望 raw deflate） | 勾选"Compression"生成的 PowerShell 脚本**运行必然报错**，编解码格式不匹配。正确做法是 `zlib.compressobj(wbits=-15)` |
| 4 | `EN:403` vs `EN:1386` | 下拉框选项字符串是 `"Click on Image"`，判断写的是 `if mode == "Click the Image"`（on / the 不一致） | 条件永远为 False，**永远走自动下载分支**，"点击图片触发"模式实际不存在 |
| 5 | `EN:1323-1324` `import pythoncom / win32com.client` | `pywin32` 未写入 `requeriments.txt` | 点击"Generate Malicious Shortcut"直接 ImportError 崩溃 |
| 6 | `EN:582-595` | 手写 PDF 的 xref 偏移量全部硬编码（10/69/170/629/749，`startxref 854`），`/Length 67` 也是硬编码 | 只要输入的 URL 长度变化，偏移量与流长度就全错，严格解析器会拒绝该 PDF；只有容错性强的阅读器能"修复"后打开 |

### 相对路径的连锁问题

- `EN:837` `os.chdir("outputs")` 在子线程里改的是**进程级**工作目录，之后所有相对路径（如 `badphish.pdf`）都会写进 `outputs/`，行为不可预测；
- 输出目录不统一：`badphish.pdf`、`macro_payload.vba`、`payload_obfuscated.ps1`、`deepfake_output.mp4` 直接落到当前工作目录，而 HTML Smuggling / 勒索模拟器用 `outputs/`、`payloads/`、`sim_ransomware/`；
- 后端是子进程启动的，工作目录继承**用户启动 main.py 时的目录**，不是仓库根目录。

---

## 四、高风险设计（P1，会造成真实损害）

### 4.1 勒索"模拟器"是就地覆写，无沙箱

`EN:1569-1586`：`fopen(filepath, "rb")` 读入 → 加密 → **`fopen(filepath, "wb")` 写回原路径**。没有：

- 备份机制；
- 目录白名单（传 `C:\Users\` 就会真跑）；
- 文件类型/扩展名过滤；
- 排除自身与系统目录；
- 二次确认对话框。

作为教学工具这是最大的一颗雷：**参数填错 = 数据不可逆丢失**。

配套问题：解密器与加密器生成的是**完全相同的 C 代码**（`EN:1622-1624` 写的是同一份 `base_code`，只有头部注释不同）。RC4/XOR 对称所以逻辑上能解，但用户容易误以为两者有区别。另外解密器源码头注释里**明文写入了密钥**：`// DECRYPTOR {name} - Key: {key_text}`，密钥落盘且随源码分发。

### 4.2 Smishing / Vishing 会真的发短信、真的打电话

`EN:1233-1285` 直接调用 Twilio 生产 API 向真实号码发送短信/发起呼叫：

- 无"演练模式 / dry-run"开关；
- 无二次确认；
- 输入错误号码 = 真实骚扰 + 真实计费；
- UI 提供了"Select Audio File"选择本地音频，但代码 `EN:1269` 只接受 `http` 开头的 URL，选本地文件必然失败（功能自相矛盾）；
- SID / Auth Token 仅在输入框做掩码显示，不加密存储，异常时 `str(e)` 可能带出请求细节。

### 4.3 C2 监听器无认证、无加密

`EN:1179-1196`：明文 TCP 反向 shell，任何能连到该 IP:Port 的人都能获得 shell；绑定 IP 由用户手填，填 `0.0.0.0` 即对全网开放。编译命令用 `shell=True` 拼接字符串（`EN:1162`），属于命令注入面。

另外 `EN:1054` 只校验 IP/Port 非空，未校验 Port 是否为数字，`EN:1171` 的 `int(port)` 会抛未捕获的 ValueError。

### 4.4 跨线程直接操作 Qt 控件

以下位置在**非 GUI 线程**里直接调用 Qt 方法，会导致随机崩溃或界面错乱（Qt 规定只能在主线程操作 QWidget）：

- `EN:1000` `self.deepvoice_status.setText(...)`
- `EN:1040/1042/1045` `self.deepfake_status.setText(...)`
- `EN:1185/1187/1192` `self.c2_terminal.append(...)`

正确做法是用 `Signal` 跨线程发射、在主线程槽函数里更新 UI。顺带 `EN:1002` 的语音线程没有 `daemon=True`，主窗口关闭后线程可能挂住进程。

### 4.5 伪 reCAPTCHA 生成器会污染 Git 工作区

`EN:931-934` 用正则**原地回写** `fake-recaptcha/src/fakerecaptcha.js` 的 `const payload = \`...\``。这是被 Git 跟踪的源文件，每次生成都会留下 diff。同时 `EN:918` 只转义了双引号，**没有转义反引号和 `${`**，payload 中含这两个字符会破坏模板字符串或造成 JS 注入。

---

## 五、工程质量问题（P2）

**UI 构建冗余**

- `EN:162-174`：deepfake 标签页里 `run_deepfake_btn` 和 `deepfake_status` 被创建两次，第一次的对象被覆盖丢弃；
- `EN:47/331`、`EN:48/374`：`lnk_tab`、`htmlsm_tab` 先创建后重建，第一个实例被丢弃；
- 标签页顺序靠 `addTab` 调用次序隐式决定，EN 与 PT-BR 两版顺序不一致；
- `EN:196-208`：C2 标签页同时存在 `c2_os_selector`（决定生成哪种载荷）和 `c2_platform_selector`（决定快捷命令）两个平台下拉框，语义重复且可不一致。

**依赖与仓库卫生**

- `requeriments.txt` 拼写错误，而 README 写的是 `requirements.txt`，按 README 执行 `pip install -r requirements.txt` 直接失败；
- 依赖清单不完整：缺 `pywin32`；PHP、gcc/mingw、clang、facefusion、ffmpeg 等外部命令完全未声明；
- `__pycache__/*.pyc`（6 个）已提交进 Git，且无 `.gitignore`；
- 无 LICENSE 文件；
- `docs/Documentation.md` 只覆盖 4 个模块，LNK / HTML Smuggling / 勒索模拟 / 二维码 / Smishing 全部无文档；
- `fake-recaptcha/index.html` 与 `index3.html` 内容重复，未说明哪份在用。

**PowerShell 混淆逻辑缺陷**

`EN:736-772`：变量替换、字符串拼接、压缩三个分支是**顺序覆盖**关系而非叠加，`result` 被后一个分支整体重写。三个选项同时勾选时，只有压缩分支生效，前两个选项静默失效。

---

## 六、可运行性评估（当前仓库状态）

| 模块 | 状态 | 说明 |
|------|------|------|
| 恶意 PDF | 部分可用 | 能生成，但 xref 偏移硬编码，兼容性取决于阅读器容错 |
| Word 宏 | 可用 | 仅写 `.vba` 文本，不生成 `.docm`，需手动植入 |
| PowerShell 混淆 | 部分可用 | Base64/IEX 可用；压缩分支有 bug；多选项互斥覆盖 |
| 远程 VBS | 可用 | 但 `os.chdir` 污染工作目录 |
| 钓鱼站点 | **不可用** | `.sites/` 缺失 |
| 伪 reCAPTCHA | **不可用** | 路径名 `.fake-recaptcha` 与实际不符 |
| Deepfake 视频 | 需外部 | 依赖 facefusion + 模型 |
| 语音克隆 | 可用 | edge-tts，实际是 TTS 朗读而非"克隆"名人声音（Obama→en-US-GuyNeural 只是换音色） |
| C2 载荷 | 需工具链 | 依平台需 mingw / gcc / clang |
| APT 攻击链 | 可用 | 纯文本展示，无执行逻辑 |
| Smishing / Vishing | 需账号 | 会真实扣费、真实外呼 |
| 恶意 LNK | **崩溃** | 缺 pywin32 |
| HTML Smuggling | 部分可用 | 自动下载可用；点击图片模式因字符串不匹配失效 |
| 勒索 / 解密模拟 | 需 gcc | 就地覆写，风险极高 |
| 钓鱼二维码 | 可用 | 依赖 qrcode + Pillow |

**结论：按仓库当前状态直接运行，15 个功能里约 4 个会直接失败或崩溃，3 个存在安全/数据风险，其余需自备外部工具链。**

---

## 七、改造建议（按优先级）

### P0 —— 让工具能跑起来

1. 统一路径基准：在 `DarkThemeApp.__init__` 里计算 `BASE_DIR` 并一律用绝对路径拼接，删除 `os.chdir()`；
2. 修正 `.fake-recaptcha` → `fake-recaptcha`；
3. 补 `.sites/`（或改为运行时提示下载 / 内置精简模板）；
4. `zlib.compress` → `zlib.compressobj(wbits=-15)`，与 `DeflateStream` 对齐；
5. HTML Smuggling 的 mode 判断改为与下拉框选项完全一致的字符串常量（建议用枚举或常量，避免再次漂移）；
6. `requeriments.txt` 改名 `requirements.txt`，补 `pywin32`，并在 README 明确外部工具链清单。

### P1 —— 消除真实损害风险

7. 勒索模拟器：强制沙箱目录（仅允许 `sandbox/` 下的相对路径）+ 加密前自动备份 + 二次确认 + 白名单扩展名；
8. 增加全局 **Dry-run 演练模式**开关，Twilio / 勒索 / C2 在演练模式下只生成不执行；
9. C2 监听器：默认只绑 `127.0.0.1`，绑非本地地址时弹窗警告；编译调用改为 `subprocess.run([...])` 列表形式，去掉 `shell=True`；
10. 所有线程改为 `Signal` 回主线程更新 UI，并统一 `daemon=True`；
11. 伪 reCAPTCHA 改为写入 `outputs/` 下的副本，不回改仓库源文件；payload 做完整转义（反引号、`${`、反斜杠）。

### P2 —— 架构重构

12. **合并双份后端**：抽取 `backend/core.py`（纯逻辑）+ `backend/ui.py`（界面）+ `i18n/*.json`（真启用 `tr()`），用 `QTranslator` 或字典查表实现语言切换，彻底消灭复制粘贴；
13. `create_tabs()` 拆成 10 个 `build_xxx_tab()` 方法，业务方法按模块拆到独立的 mixin 或 service 类；
14. 补 `.gitignore`（`__pycache__/`、`outputs/`、`payloads/`、`sim_ransomware/`、`.sites/`）、补 LICENSE、补齐文档；
15. 如需用于企业内部钓鱼演练，建议新增：邮件投放与模板管理、追踪像素/唯一链接识别点开率、部门维度统计报表、演练授权与白名单、结果导出 PDF。

---

## 八、与"钓鱼邮件演练"场景的匹配度

如果用户目标是**企业内部钓鱼邮件演练**，本工具的适配度较低，理由与改造方向：

- 它不含**邮件投递**能力（无 SMTP/API 发信、无收件人管理、无发送节流），只有"造载荷"和"托管钓鱼页"；
- 没有**追踪与统计**，无法回答"多少人中招、哪个部门风险高"——而这是演练的全部价值所在；
- 钓鱼页面依赖 PHP + Zphisher 模板，在 Windows 办公环境部署成本高；
- 更务实的路线：保留它的**载荷生成与演示部分**用于教学，演练平台另选型（如 Gophish、King Phisher）或自研一套"发信 + 追踪 + 报表"的最小闭环。

---

*本报告基于静态代码分析，未实际运行工具。所有行号以 `backend/ShadowPhish-EN.py` 为准，PT-BR 版行号略有偏移（约 ±14 行，后半段偏移更大）。*
