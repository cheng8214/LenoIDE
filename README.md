# LenoIDE

用 Leno + LenoSDL3 写的 Leno 语言 IDE。当前是 VSCode 风格的界面壳：
左侧活动栏 + 资源管理器、中间多标签代码编辑器（行号 + 语法着色）、
底部终端、右侧预留面板（代码结构 / 属性 / AI）。

启动时是**空工作台**（不预置演示工程）：标题只显示 `LenoIDE`，资源管理器提示
「没有打开的工程」。用 `文件 → 新建工程` / `打开工程…` 装载真实目录后才会有标签与树。

## 运行

需要 Leno 工具链的 `build\leno.exe` 与 LenoSDL3 模块（见 `leno.toml`）：

```bat
cd /d D:\CLeno\LenoIDE
D:\CLeno\Leno\build\leno.exe ide.leno
```

无头自检（截图后退出，用于 CI / 对比）：

```bat
set IDE_SHOT=%TEMP%\ide.png
set IDE_SHOT_AT=12
D:\CLeno\Leno\build\leno.exe ide.leno
```

交互自检（打开 README.md + 写控制台 + 截图）：

```bat
set IDE_SHOT=%TEMP%\verify.png
set IDE_SHOT_AT=12
D:\CLeno\Leno\build\leno.exe tools\verify_ui.leno
```

「关于」浮层自检（打开浮层 + 截图，核对 Leno 官网 / GitHub / Gitee 链接行）：

```bat
set IDE_SHOT=%TEMP%\about.png
set IDE_SHOT_AT=12
D:\CLeno\Leno\build\leno.exe tools\verify_about.leno
```

## 文件结构

```
ide.leno                 入口：建窗 / 主循环 / 截图自检
leno.toml                包元数据（依赖 LenoSDL3）
app/
  app_ctx.leno           IdeApp：控件引用 + 状态
  app_layout.leno        VSCode 式三栏布局（Splitter 嵌套）
  app_actions.leno       菜单 / 工具栏 / 树节点的动作（保存 / 运行 / 清理缓存）
  new_project.leno       新建工程浮层对话框 + 三种模板
  about.leno             关于 LenoIDE 浮层
  project_props.leno     工程属性浮层（读 leno.toml：名称/版本/入口/依赖）
  options.leno           「文件 → 选项」浮层（视图/编辑器开关，落盘）
  confirm.leno           通用确认浮层（关闭未保存标签）
  find.leno              查找 / 替换浮层 + 跳转行浮层
  palette.leno           Ctrl+P 快速打开文件 / Ctrl+Shift+P 命令面板（共用筛选弹层）
  bookmarks.leno         行书签（Ctrl+F2 / F8，行号栏点击也能切）
  search.leno            在工程中查找 / 替换浮层（按文件分组、点击跳转）
  refactor.leno          重命名符号（全工程标识符） / 格式化文档
ui/
  theme.leno             浅色主题、字号、图标路径（唯一事实来源）
  title_bar.leno         自绘标题栏 + 嵌入式菜单
  toolbar.leno           图标工具栏
  activity_bar.leno      最左活动栏（图标 + 选中指示条）
  explorer.leno          工程资源管理器（带图标树）
  toolbox.leno           控件工具箱（目录搜索 + 光标处插入 createXxx 代码）
  designer.leno          设计器：窗口预览 + 拖拽控件写回 x/y
  editor.leno            多标签代码编辑区（行号 + 语法高亮）
  highlight.leno         语法着色：词表/扩展名全部从 assets/syntax/leno.json 读
  console.leno           底部终端（输出 + 命令输入）
  side_panel.leno        右侧面板：属性（控件树）/ 引用 / AI 助手 三个页签
  status_bar.leno        状态栏
data/
  tree.leno             资源树（从真实目录生成；深度 4 层 / 最多 1200 项）
  index.leno            全工程轻量符号索引（大纲页 / 重命名判定）
  widget_tree.leno      控件树解析（createXxx / 内联控件 + 挂载关系 + 属性提取）
  project.leno          leno.toml 最小解析（name/version/entry/requires）
assets/icons/            工程自带图标（tools/gen_icons.py 生成）
assets/syntax/leno.json  高亮配置：extensions（哪些文件高亮）+ 关键字/类型/函数名/注释/引号
tools/
  gen_icons.py           图标生成脚本（纯标准库写 PNG）
  verify_ui.leno         无头交互自检脚本
  verify_about.leno      无头自检：打开「关于 LenoIDE」浮层并截图
final.png                最终界面截图
```

## 布局

```
TitleBar（菜单嵌入）
├── Toolbar                                  (38px)
├── body: 活动栏(48px) | outer
│   ├── outer(H)   左栏(资源管理器 / 控件工具箱) | inner
│   │   ├── inner(H)   center | 右侧预留面板
│   │   │   └── center(V)  多标签编辑区 | 底部终端
└── 状态栏                                    (24px)
```

各条分割线都可拖；`视图 → 重置布局` 恢复默认比例。

## 控件树（2026-12-06）

右侧「属性 → 控件树」解析**当前文本标签**的源码，列出控件层级：

- 识别 `var x = SDL3.createButton(…)` / `Button b = win.addButton(…)` / `app.foo = createBar(…)`
  （变量名取 `=` 左边最后一个标识符，`app.outer` ⇒ `outer`）
- 识别挂载：`parent.add(child, …)` / `setPageLayout(n, child)` / `setLayout*` / `set_body` /
  `setRoot*` / `set_content` / `set_first` / `set_second` / `add_at`
- 行尾灰色徽标 = 源码行号；悬停显示节点名与行号；点节点 ⇒ 编辑器跳到该行并交还键盘焦点，
  同时树下方属性区显示「类型 · 名称 · 行号 + 常用属性」
- 标签右侧的 `text` / `title` / `placeholder`（支持 opts 跨多行）会跟显示在类型名后
- **内联控件**（`root.add(SDL3.createLabel({…}))`，不赋值）也列出，显示为 `(内联)`，
  父节点取同一行左侧最近的 `.add` / `setXxx` 接收者
- 属性区展示并可编辑 `text/title/placeholder/x/y/w/h/align/font_size/bg_color/border_color/radius`：
  在输入框里改完按 **Enter** 写回源码（走编辑器的替换/撤销链路）；字符串自动补引号
- 下方「新增属性」按控件类型列出可加的键（默认值自动填好），点「添加」写进 opts 末尾
  （例如 Label 只列 `text/x/y/align/font_size`，避免塞进该控件不支持的选项）
- 刷新时机：打开 / 切换 / 关闭标签、保存、标题右侧刷新按钮
- 当前限制：只解析当前文件（跨文件挂载暂不列）

## 控件工具箱（2026-12-06）

左栏底部是「控件工具箱」（固定高度、无外框，与资源管理器同一套标题栏样式）：

- 控件：按钮 / 文本 / 输入框 / 复选框 / 单选框 / 下拉框 / 滑块 / 进度条 / 图片
- 点一下在**光标处**插入对应的 `var xxx = SDL3.createYyy({…})`：
  - 变量名自动去重（`btn` / `btn2`…）；光标在空行时会保留当前缩进
  - 当前文件没有 `import "SDL3"` 时自动补一行 import
  - 插入后立即刷新右侧控件树
- 搜索框实时过滤（中文名 / 控件类型 / 变量前缀都能搜）
- `视图 → 控件工具箱` 显隐（勾选态持久化）；资源管理器与工具箱都隐藏时左栏整列收起

## 设计器（2026-12-06）

底部「设计器」页把当前文本标签解析成**窗口预览**（不执行源码）：

- 找 `createWindow` 的 `w/h/title` 画窗口框，20px 网格；有 `x/y/w/h` 的控件按源码位置画
- HBox / VBox 的子控件按 `pad_x/pad_y/spacing` 做一版近似排版；叶子控件没写尺寸时用自然尺寸
- 点预览里的控件 ⇒ 右侧属性表单同步选中、编辑器跳到对应行
- 拖动**非容器**控件 ⇒ 松手后把 `x` / `y` 写回源码（没有这两个属性会自动新增，支持撤销）
- 编辑器文本一变（打字 / 改属性）⇒ 下一帧自动重解析，预览实时跟随
- 限制：容器控件不能直接拖（请在源码里调布局）；布局排版是近似值；暂不支持缩放 / 运行预览

## 新建工程

菜单 `文件 → 新建工程` 或工具栏第一个按钮，弹出浮层对话框（模态、不建 OS 窗口）：
填工程名、父目录，选三种模板之一：

- **控制台程序**：`main.leno` + `leno.toml`，用 `print` 输出
- **窗口程序 (SDL3 · .ui 布局)**：`leno.toml`（含 `[requires] LenoSDL3`）+ `main.leno` + **`ui/main.ui`**
  —— **一个窗口一个 .ui**：结构和样式都在 JSON 里，`main.leno` 只写行为（按 id 绑事件）
- **窗口程序 (SDL3 · 手写代码布局)**：`main.leno` + `leno.toml`，控件直接在代码里
  `createXxx({x,y,…})` 建、`win.add()` 摆位（不用 .ui，想完全掌控就选这个）
- **纯库 / 模块**：`lib/<工程名>.leno` + `leno.toml`，无窗口无控制台，导出 `add(a,b)` 示例

创建后在父目录下生成 `<工程名>/` 文件夹，IDE **直接进入这个真实工程**：标题栏显示工程名、
资源管理器按目录重建、自动打开生成的 `main.leno`（纯库模板打开 `lib/<工程名>.leno`）；
切换工程时旧标签会关掉。生成工程已实测可编译运行（`leno main.leno` 输出正确）。

`保存位置` 右侧的 **浏览…** 调系统目录选择框；底部 **打开已有工程** 选一个目录后：
标题栏显示该工程名、左侧资源管理器按真实目录重建（隐藏项 / `node_modules` / `dist` 跳过，
深度 4 层、最多 600 项），有 `main.leno` 就顺手打开。菜单 `文件 → 打开工程…` 走同一路径。

⚠ **历史坑（2026-12-05 已在 Leno 框架层修掉，别把它当"不能改 struct"）**：给 `IdeApp`
中间加字段后，ui 模块曾读到错位的字段（新增字段读出来是 `console` 的 `Edit`）。
根因不是 struct 布局，而是 `.lenomc` / `.lenosymc` 的依赖失效判定有 TOCTOU：入口
`ide.leno` 先 import `app_ctx`，它的缓存头在本轮先被刷新；轮到 ui 模块校验缓存时读到的
已是新快照 ⇒ 旧字节码（旧字段索引）被判有效。修复后两份缓存头都记录「编译那一刻的
源码闭包快照」并逐项与当前源码比对，与 import 顺序无关
（回归用例：LenoLang `assert/test_module_cache_dep_invalidate.leno` 场景 4）。

现在把对话框状态放回 `IdeApp` struct 也不会错位；当前仍放在 `app_actions.leno` 的模块级
变量里，只是因为它是**单例**，并不是在规避这个坑。

## 一个窗口一个 .ui（2026-12-06）

窗口工程不再把 UI 写在代码里，而是**一份 .ui（JSON）描述结构 + 一份 .leno 写行为**：

```
DemoApp/
  main.leno        # 入口：load_ui + w.bind 按 on 声明绑事件
  ui/main.ui       # 窗口树（JSON，设计器就是它的可视化编辑器）
  leno.toml
```

```leno
var w = SDL3.load_ui("ui/main.ui")     // 相对路径按入口脚本所在目录解析
w.bind({"on_btnHello_click": func() { ... }}) // 按 .ui 里的 on 名字绑行为（只此一套）
w.label("lblTip").set_text("...")      // 按 id 取控件（类型化，找不到返回 null）
w.win.run(..., func(Renderer r) { r.clearColor(w.bg) })
```

```json
{ "title": "DemoApp", "w": 640, "h": 420, "bg": "#F7F8FA",
  "children": [
    { "id": "btnHello", "type": "Button", "x": 28, "y": 108, "w": 140, "h": 38,
      "text": "点我", "style": "primary", "on": { "click": "on_btnHello_click" } }
  ] }
```

要点：

- `type` 是**控件类型**，按钮样式要用 `style`（不写 `type: "primary"`，否则会把控件类型覆盖掉）
- 颜色写 `"#RRGGBB"` / `"#RRGGBBAA"`；布局容器（HBox/VBox）子项可用 `basis/grow/shrink/align/expand`
- `w/window` 级别的 `bg` 会读出来给 `clearColor` 用（不用在 .ui 里写颜色映射逻辑）
- 为什么不是"设计器改源码"：JSON 是数据，改哪里就是哪里 —— 不需要文本扫描和定点替换
  （之前设计器踩的 `.addXxx` 漏解析、`locate_prop` 定位偏、改完要按回车，全部来自那一层）

### UI 文件与代码的约定（2026-12-06）

打开 `.ui` 文件 = **主区打开设计页**（不是文本）：画布上直接拖/缩控件、底部工具箱拖进来新增，
松手就把 `x/y/w/h` 写回 `.ui`。左栏有 **资源管理器 / UI 设计器** 两个页签，后者列出工程里所有 `.ui`。

约定（越早定下来越好，后面的"双击选回调"要靠它）：

| 约定 | 说明 |
|---|---|
| 一个窗口一个 `.ui` | 放 `ui/` 下；`main.leno` 里 `SDL3.load_ui("ui/main.ui")` |
| 每个控件必须 `id` | 设计器新增控件会自动给 `ctrlN`；代码**只按 id** 找控件/绑事件 |
| `type` vs `style` | `type` 是控件类型；按钮样式写 `style: "primary"` |
| 事件只有一套绑定 | `.ui` 存 `"on": {"事件": "handler名"}`，代码用 `w.bind({...})` 按名字注册；不再另写 `w.on_click`，设计器遇到旧 `on_click` 会原地转成 `bind` |
| `.ui` 只存绑定名 | handler 没注册/签名不对会在 `w.bind` 时明确报错并返回未绑定名单；`.ui` 本身不含代码，永远可单独预览 |

### 双击控件选回调（2026-12-06 已实现）

在 `.ui` 设计页**双击控件** → 弹窗左列是该控件支持的事件（`click` / `change` / `text`，
事件表来自框架 `SDL3.ui_events`，和运行时 `bind` 同源），右列是入口 `.leno` 里已有的零参 handler
＋一条「＋ 新建 …」；选完写进 `.ui` 的 `on`，并在入口代码末尾补一个空函数骨架（已存在则不重复补）。

```json
{ "id": "btnHello", "type": "Button", "text": "点我",
  "on": { "click": "on_btnHello_click" } }
```

```leno
var w = SDL3.load_ui("ui/main.ui")
w.bind({
    "on_btnHello_click": func() { ... }
})
```

确定时**自动在 `load_ui` 之后、`win.run` 之前插入一段内联闭包骨架**（已存在同名绑定则不重复）：

```leno
w.bind({
    "on_btnHello_click": func() {
        // 点击 click
    }
})
```

`w.bind({...})` 会返回**没绑定成功的名字**，并直接打印错误：`.ui` 里写了名字但代码没注册、
闭包签名不对（必须零参）、或事件名不被该控件支持，都会在运行时明确报出来，不再"点了没反应"。
`w.unbound()` 可随时列出 `.ui` 已声明但还没兑现的名字。

用内联闭包而不是模块级具名函数，是因为后者抓不到 `main()` 里的局部 `w`（写不了 `w.label(...)`）；
闭包既能按 `.ui` 里的名字注册，又能像 `w.on_click("id", func(){...})` 一样捕获 `w`。
不要再另写 `w.on_click("btnHello", on_btnHello_click())` —— 带括号是立刻调用，不是传函数。

带参事件（下拉/滑块/勾选/列表/选项卡的 `change`）由框架
在 `bind` 里包一层丢弃实参的适配器，所以不用为签名分心。入口文件按 `leno.toml` 的
`package.entry` 找（没有就用同级 `main.leno`）；已打开的标签改内存文本并标脏，否则直接写磁盘。

### 浮层 .ui（`kind: "overlay"`，2026-12-08）

浮层的卡片内容也**单独放一个 `.ui`**，根上加 `"kind": "overlay"`：

```json
{ "kind": "overlay", "title": "登录", "w": 420, "h": 260, "radius": 12, "scrim": 140,
  "children": [
    {"id": "lbl", "type": "Label", "x": 24, "y": 18, "text": "账号"},
    {"id": "edit1", "type": "Edit", "x": 24, "y": 52, "w": 300, "h": 34, "placeholder": "请输入账号"},
    {"id": "ok", "type": "Button", "x": 24, "y": 108, "w": 120, "h": 36, "text": "确定",
     "on": {"click": "on_ok"}}
  ] }
```

```leno
var w = SDL3.load_ui("ui/main.ui")
var ov = SDL3.load_ui_overlay(w.win, "ui/login.ui")
ov.bind({"on_ok": func() { ov.close() }})
ov.show()
```

- `w/h` 是**整张卡片**（含 40px 标题行）；children 的 `x/y` 从标题行下方的内容区算起
- `radius` / `scrim`（遮罩不透明度 0-255）可选；`on` 绑定和主窗口同一套 `bind`
- 新建入口：左栏「UI 设计器」顶部 **+ 浮层**，或 `文件 → 新建浮层（弹窗）...`；
  输入名字后自动生成 `ui/<名字>.ui` 并打开设计页（默认带标题、取消、确定）
- 设计器打开这种 `.ui` 会自动画遮罩 + 标题栏；点空白显示「浮层属性」
- 一个浮层一个 `.ui`，主窗口 `.ui` 不引用浮层；浮层里的嵌套容器建议用 HBox/VBox（绝对坐标容器会被拍平到卡片内容区）

## 工程文件 `.lenoide`（2026-12-06）

LenoIDE 不是通用编辑器，"打开文件夹"太松：工程该带的信息（显示名、入口、有哪些窗口）没地方放。
所以有了自己的工程文件 —— 一个工程一个 `<名字>.lenoide`，放在工程根：

```json
{ "kind": "lenoide.workspace", "version": 1,
  "name": "Win1",
  "entry": "main.leno",
  "windows": ["ui/main.ui"] }
```

- **根目录 = 文件所在目录**（不存绝对路径 ⇒ 工程能整体搬走、能进 git）
- 三种打开方式：`文件 → 打开工作区 (.lenoide)...`、资源管理器/新建时自动生成、
  **命令行**：`leno ide.leno <工程目录|xxx.lenoide>`
- 打开文件夹时若没有 `.lenoide` 会自动补一个（名字取 `leno.toml` 的 name，窗口列表扫 `ui/*.ui`）
- 布局比例 / 打开过的标签仍存全局 `settings.json`：那是"这台机器"的状态，不是工程内容

## 工程、运行与打包（2026-12-06）

- **工程模型**：打开工程时解析 `leno.toml`（`[package]` 的 name/version/description/entry、
  `[requires]` 的模块名）；入口 = `entry` 键，缺省用 `main.leno`。
  `文件 → 工程属性` 可**编辑**名称/版本/入口/描述并原地写回 leno.toml（保留 authors/requires 等）。
- **最近工程**：`文件 → 最近工程` 子菜单（最新在前、最多 12 条、持久化，可一键清除）。
- **运行工程**：`运行 → 运行工程` 打开入口文件并运行（自动保存当前文件）；`运行当前文件` 仍是 F5。
- **打包**：`构建 → 打包 / 发布`（工具栏 build 图标 / 命令面板）先弹「打包选项」浮层，
  可选输出目录（默认工程 `dist/`）、单文件（`--onefile`）、控制台（自动 / 强制显示 /
  无控制台）、打包目标（`--pack-target=`：Windows x64 / Linux x64 / macOS arm64，交叉打包内置
  `leno/leno_vm_linux_x64` / `leno/leno_vm_macos_arm64`）、编译期 target 条件（`--target=`，留空跟随打包目标）与图标
  （写回 `resource.toml [pack] icon`）；
  浮层里有命令预览，确认后输出实时进终端。单文件/图标会写回 `resource.toml [pack]`——
  编译器里 `onefile = true` 会强制单文件，光靠命令行不给 `--onefile` 关不掉。
  打包用的 leno 默认为当前解释器，LenoIDE 自身打包后可用环境变量 `LENO_EXE` 指定编译用的 `leno.exe`。
- **保存全部**：`文件 → 保存全部`（Ctrl+Shift+S）；**关闭全部标签**：`文件 → 关闭全部标签`
  （有未保存时确认一次）。
- **编辑菜单已接线**：撤销 / 重做 / 复制 / 剪切 / 粘贴 / 全选 / 缩进。
- **选项**：`文件 → 选项` 提供自动换行 / 缩进参考线 / 当前行高亮 / 颜色色块四个开关，
  应用后即时生效并落盘。

## 源代码管理与 diff（2026-12-15）

左栏「源代码管理」页（活动栏 Git 图标）基于 `LenoGit`（纯 Leno 调系统 git）：

- 分支名 + 「已暂存的更改 / 更改」两组文件树（同一文件暂存+未暂存可同时出现在两组）；
  点文件在**主编辑区打开 unified diff 标签**（`a.txt（diff）` / `a.txt（暂存 diff）`）：
  增删行绿/红文字 + 淡底、hunk 头主色、只读、行号栏可点击。
- **diff 上/下跳改动**：面包屑条右上角 ↑/↓ 按钮（就在分屏按钮左边）在 `@@` 改动块间循环跳转。
- **逐行/整块暂存与取消暂存**：点 diff 行号栏的 `+` / `-` 行暂存/取消暂存该行，
  点 `@@` 行号暂存/取消暂存整个改动块；用 `git show` 取 index/HEAD 原文 +
  按 hunk 重建内容 → `hash-object -w` → `update-index --add --cacheinfo` 写回 index；
  未跟踪文件会合成全 `+` diff，可只暂存其中几行（自动变已跟踪）；保留 CRLF 与末尾无换行符。
  合并冲突文件（`@@@` 组合 diff）只读展示并提示手动解决，禁用逐行暂存。
- **SCM 操作按钮**：第一排 提交（消息走 stdin `-F -`）/ 暂存全部；
  第二排 修订（amend，消息为空沿用原提交信息）/ 暂存（stash push -u）/ 弹出（stash pop）；
  第三排 列表（Stash 浮层：应用 / 弹出 / 删除任意条目）、推送（push）、拉取（pull --no-edit）。
  push/pull 走 `_spawn_pipe` 后台执行，不阻塞界面（结果回来写日志/状态栏，180s 超时中止）。
- 局限：合并冲突不提供图形化解决；无 rebase / force push / 进度流式显示；只认 PATH 里的 git。

## AI 助手（2026-12-19）

右侧面板「AI 助手」页（活动栏 AI 图标 / `Ctrl+Shift+I`），走 OpenAI 兼容的 `/chat/completions`：

- 对话区是**VS Code 风格列表**：用户消息浅蓝底；助手消息不再套大气泡，而是
  「✓ 已完成 2s」状态行 + 可折叠「深度思考」限高滚动区 + 工具动作行（已读取/已搜索/编辑/新建，编辑带 `+新增 -删除`）
  + 正式回复纯文本 + 「复制 / 插入」。宽度跟随右栏拖动自适应。
- **流式输出**：请求用 `stream:true`，服务端 SSE 逐帧回传；「深度思考」和正式回复都是边生成边出现，
  不再等整段完成才一次性显示。
- **AI 改文件（OpenAI tools）**：请求带 `tools`，worker 支持多轮 tool_calls：
  `read_file` / `list_dir` / `search_files`（只读）+ `edit_file` / `write_file`（需在选项页开启
  「允许 AI 修改文件（工程目录内）」，默认开启）。所有路径限制在工程根内（没有打开工程时退到当前文件目录）；
  写盘后通过主线程 `editor.reload_open_text` 刷新已打开标签，并通知 LSP / 大纲 / 资源树 / SCM。
  动作行会展示工具结果，例如 `✓ 编辑 app/ai.leno +7 -2`。
- 配置：`文件 → 选项 → AI 助手` 填 Base URL（如 `https://api.openai.com/v1`，也支持直接填完整 endpoint）、
  API Key、模型、系统提示词；可勾选「附带当前文件 / 选区作为上下文」（**选区优先**，没有选区才给全文，
  全文上限 12000 字符，避免大文件把请求撑爆/烧掉太多 token）。
  「供应商」行有**本地模型**快捷预设：一键填入 `http://127.0.0.1:8080/v1/chat/completions` /
  `qwen4-35b-a3b-local` / `local`，再点「应用」保存；`OpenAI` 按钮可恢复默认配置。
- 模型返回 `reasoning_content` / `reasoning` 时，助手气泡上方会显示**「深度思考」折叠区**（默认展开，
  点标题收起）；复制/插入只取正式回复，不带思考文本。
- 用法：输入框 `Ctrl+Enter` 发送（`Enter` 换行），请求期间不能重复发送；回复完成后点「插入」把最后一条
  回复写进当前编辑器（有选区时替换选区），「复制」进剪贴板，「清空」清当前对话。
- 实现：`app/ai.leno` 用 `WebNet`（LenoWeb 的 libcurl 客户端）在 `threads.start` worker 里 POST
  （工具循环也在 worker；`app/ai_tools.leno` 只做纯文件读写，不碰 UI），
  主线程 40ms 轮询 `Channel` 刷 UI。为此**反哺框架**：给 `LenoWeb/lib/web_net.leno` 的 `HttpClient`
  补了 `onData(func(string):void)` 钩子（libcurl WRITEFUNCTION 每收到一片字节就回调；容器对象捕获，
  回调在调用线程执行）。**不用 `LenoHTTP`**（那是服务端模块），也不用 `postJson` ——
  `web_net.leno:707` 会把 `Authorization` 头整表换成只有 `Content-Type`，OpenAI 兼容接口会 401。
- 配置存 `~/.lenoide/settings.json` 的 `ai` 分组，API Key 明文保存（选项页用星号显示），
  别把该文件放进共享工程；「视图 → 重置布局」不会清掉 AI 配置。
- 边界：聊天记录不跨重启、markdown 以纯文本显示（不渲染富文本）；服务端不认 `stream:true` 时
  自动回退到整段 JSON 解析。AI 工具只做文件读写，不执行终端命令；脏标签（未保存修改）不会被 AI 覆盖刷新。

## 标签页 / 书签 / 面包屑（2026-12-11）

- **标签拖拽重排**：在页签上按住左键拖到别处松手即可换位置（框架 `TabControl.move_page` 负责搬页，
  `on_reorder` 回调让 IDE 同步 `tabNames/路径/脏标记/editors` 等平行数组 —— 顺序必须一致，
  否则关标签会关错文件）。拖动时目标页签左缘有一条竖线指示落点。
- **关闭其他 / 关闭右侧**：`文件 → 关闭其他标签`（Ctrl+Alt+W）/`关闭右侧标签`；有未保存修改时
  先弹一次确认，确认后**从大到小**删（下标不失效）。
- **书签**：`Ctrl+F2` 切换当前行、`F8`/`Shift+F8` 上一个/下一个（到头绕回）；**点行号栏**也能切。
  行号栏左侧画橙色小方块（框架 `Edit.set_marks`；当初因为 Edit 方法数到 255 上限，走
  `SDL3.edit_set_marks()` 模块级函数；2026-12-13 起上限 65535，API 保持不变）。已知限制：存行号、不做编辑位移跟随、不持久化。
- **面包屑**：页签上方一条 22px 的路径条，显示 `文件 › 结构 › 函数   行 N`。符号取 `data/index`
  的轻量索引（只看顶层 func/struct），按光标行找最近的外层 struct + 最近的 func；
  200ms 轮询更新（Edit 没有暴露"光标移动"回调，轮询零风险）。缓存 key = 路径 + 文本长度。

## 编辑器左右分屏（2026-12-15）

把编辑区从单栏变成 VSCode 式**两个独立编辑区**（各开各的标签、各自的光标/面包屑）：

- 开关：`视图 → 左右分屏` 或 `Ctrl+Shift+\`；`Ctrl+1` / `Ctrl+2` 切左 / 右栏；
  `视图 → 在另一编辑区打开` 把当前文件在另一栏再开一份（独立视图、独立光标）；
  资源管理器右键「在侧边打开」对文件会自动分屏并在右侧编辑区打开（目录仍在右侧面板列内容）。
- 两栏之间是框架 `Splitter`（可拖动、比例持久化）；分屏状态与比例存 `~/.lenoide/settings.json`
  的 `layout.split` / `layout.editorSplit`，重启保持。切工程时两组标签一起清空。
- 实现要点（`ui/editor.leno` 的 `EditorGroup`）：框架 `TabControl` 是纯实例状态，两组互不干扰。
  `app.tabs / app.editor / app.editors / tabPaths…` 始终是**当前活动组**的投影——Leno 的 Array 是
  引用语义（`b=a` 后 `b.add()` 会改 `a`，实测），所以切组只要把这些字段换成目标组的数组，
  `app_actions` 里 120+ 行单组引用一行都不用改。回调闭包捕获组号，事件来自哪组就先
  `switch_group` 到哪组；每个 Edit 还挂 `on_click` 切组。切组时面包屑缓存强制失效。
- **局限**：两组的会话标签不分别持久化（重启后第二组是空的，但分屏状态保留）；跨组拖标签、同文件两栏的滚动同步未做。

## 快速打开 / 命令面板（2026-12-11）

- **快速打开（Ctrl+P）**：弹层里输入文件名或路径片段即筛选。文件清单按工程目录递归扫
  （深度 8、跳过 `.xxx` 隐藏目录与 node_modules、跳过 exe/dll/png 这类二进制，最多 4000 项），
  带 60 秒缓存。排序分档：名字全等 > 名字前缀 > 名字包含 > 路径包含，取前 40 条。
  `↑↓` 选、`Enter` 打开、`Esc` 关；点某一行也直接打开。
- **命令面板（Ctrl+Shift+P）**：同一套弹层换成命令表（36 条：文件/编辑/视图/运行/构建/帮助），
  输入即筛，`Enter` 执行。执行统一转给 `app_actions.menu`，所以和菜单项走同一份代码路径，
  不会出现"面板里能点、菜单里行为不一样"。
- 两者共用 `app/palette.leno`。该模块**不 import app_actions**（会被反向 import 成环），
  命令运行器由 `ide.leno` 注入。

## LSP（代码诊断，2026-12-06）

`lsp/win64/leno_lsp.exe` 是 Leno 的 language server，这里接了**诊断**这一条链路：

- 打开文件、保存文件后各自动跑一次诊断（异步、不阻塞界面）
- **编辑时也会自动诊断**：停手约 700ms 后跑一次（防抖，打字过程中不启动进程）。
  检查送的是**编辑器内存里的文本**（`lsp/client.leno` 的 `text_of`），
  所以未保存的修改同样立刻有波浪线 / 问题条目，不必先按 `Ctrl+S`
- 结果显示在底部 **问题** 页（VSCode 形态的树）：第一行汇总「N 个错误，N 个警告」，
  按文件分组（行尾是条数，悬停显示完整路径），每条诊断带错误/警告图标 + 行尾「行 6, 列 13」；
  **点一条就跳过去**（打开文件、选中那个范围、光标与视图跟到行）。页签「问题」右侧是
  计数徽标（有错误红底、只有警告琥珀底）。
  编辑器里画**波浪线**（VSCode 同款）：从诊断那一列一直标到行尾（LSP 的 range 常只有一个
  标识符宽，只标 range 会只剩"开头一丢丢"看不清）；红色错误 / 黄色警告 / 蓝色信息。
  **鼠标停在波浪线上约 0.5 秒**会弹出浮层，显示级别 + 完整消息 + `文件:行:列`。
- **鼠标悬停代码符号约 0.35 秒**弹出 LSP `textDocument/hover` 说明（变量类型、函数签名/文档、
  所属文件与行列）；悬停在诊断波浪线上时优先显示诊断浮层。
  服务端的 markdown 会去掉反引号/粗体/分隔线后再显示。
  状态栏显示「N 个错误 / N 个警告」
- **跳转定义 / 查找引用**：`编辑 → 跳转定义`（F12）/ `查找引用`（Shift+F12），
  编辑器**右键菜单**里也有这两项（Edit 自带菜单可扩展，自定义 id 经 `on_context_select` 回应用）。
  定义直接打开目标文件并定位；引用结果显示在右侧「引用」页签，点条目跳转。
  所有已打开标签都会同步给语言服务（多文档 didOpen）⇒ 引用可跨已打开文件；
  未打开的文件不参与索引（全工程索引待做）。
- `运行 → 检查代码（LSP）` 可手动触发，并自动切到「问题」页
- **`.ui on` ↔ `w.bind` 静态对账（2026-12-15）**：每次诊断落地时 `app/ui_bind_check.leno` 会扫
  当前 `.leno` 里 `load_ui / load_ui_overlay / load_ui_dialog("x.ui")` 的接收变量、该变量
  `.bind({...})` 的顶层 key，以及 `.ui` JSON 里所有 `on` 值做双向核对：缺 bind 回调报**错误**
  `UI_BIND_MISSING`，bind 里多出未被引用的回调报**警告** `UI_BIND_UNUSED`，直接进问题面板与波浪线
- **选项会持久化**（`~/.lenoide/settings.json`）：三根分隔条比例、面板显隐、自动换行 /
  缩进参考线 / 当前行高亮 / 颜色色块 / 自动保存、底部页签、窗口尺寸、最近工程、
  会话（打开的标签 / 活动文件 / 光标）—— 重启后保持上次的选择，
  不再每次归零。视图菜单里每切一次开关就立刻落盘；退出时再存一次（捕捉拖动分栏、
  切页签、改窗口大小）。「视图 → 重置布局」会把它们一起恢复成默认值并落盘
- **代码补全**：**输入时自动弹**——打满 2 个字符、或刚敲 `.` 后停手约 120ms 就拉候选；
  `Ctrl+Space` 也可手动拉（那时前缀为空，拉全量）。候选框是**编辑器内建**的（贴着光标画）：
  `↑↓` 选、`Enter`/`Tab` 接受、`Esc` 关、**点一下候选直接选中**；
  点编辑器别处 / 点到别的控件会立刻收掉；接受时用 `insertText` 替换光标前那个词。
  数据来自 LSP `textDocument/completion`（服务端有完整的成员/模块/类型推断引擎），
  客户端再按已输入前缀过滤一次、并把函数/方法/变量排在关键字前面
- 传输：**常驻管道会话**（不再是一次性拉起）。子进程只启动一次：initialize /
  initialized 只发一次，打开文件发 `didOpen`（带编辑器内存文本），之后每次编辑发
  `didChange`；客户端每 40ms 从管道非阻塞读、按 `Content-Length` 拆帧。
  切工程 / 退出时 `_kill`（job 带 `KILL_ON_JOB_CLOSE`，IDE 崩了也不会留孤儿进程）。
  管道 API 是 Leno 运行时补的 `_spawn_pipe / _pipe_write / _pipe_read / _pipe_alive`
  （`src/module/sys/sys.c`，回归用例 `assert/test_spawn_pipe.leno`）。

## 编辑与运行

- **工程级替换**（2026-12-09）：`在工程中查找` 浮层下方加了替换框与「全部替换」。
  与查找同一套大小写不敏感口径、逐行替换；打开中的标签用内存文本替换后同步写盘并清脏，
  未打开的文本文件直接写回，保留原 CRLF/LF。
- **工程符号大纲**（2026-12-09）：右侧新增「大纲」页签，轻量扫描全工程 `.leno` 的
  `func / struct / cstruct / enum / face / clib` 与 `main()`，按文件分组显示行号，点一条跳到对应行；
  打开工程、切标签、保存、资源树刷新时自动重建（600 文件 / 4000 符号上限）。
- **重命名符号**（2026-12-09）：`编辑 → 重命名符号…`（F2），扫描工程内 `.leno` 的完整标识符，
  跳过字符串与注释；会同步已打开标签并写盘。
- **格式化文档**（2026-12-09）：`编辑 → 格式化文档`（Shift+Alt+F），按花括号层级统一 4 空格缩进、
  去行尾空白，只改当前标签并标脏，不自动保存。
- **在工程中查找**：`编辑 → 在工程中查找…`（Ctrl+Shift+F），左侧活动栏的搜索图标也可打开。
  扫描工程内 `.leno/.md/.toml/.json/.txt/.yml/.yaml`，按文件分组显示命中行；点结果跳到对应行。
  上限：800 个文件 / 300 处命中 / 单文件 512KB（跳过 .git、node_modules、dist、build 等）
- **会话恢复**：退出时记下打开的标签、活动文件与光标位置；下次启动自动重开
  （文件已被删除则跳过）。最多恢复 20 个标签。
- **自动保存**：`文件 → 选项` 里打开；编辑停手约 0.9 秒自动写回当前标签（默认关）

- 标签标题带 `•` 表示有未保存修改；关闭这种标签会弹确认（取消则不动）
- `Ctrl+S`（或工具栏磁盘按钮）：把当前标签真实写回磁盘；保存后 `•` 消失
- `F5`（或工具栏 ▶）：**异步**运行当前文件，输出**实时**刷到终端（双向管道
  `_spawn_pipe`，不阻塞界面）；程序 `input()` 时直接在终端里输入、回车就发给它。
  空闲 2 分钟没有任何输出/输入才判卡住并终止；`运行 → 停止` 可随时中止
- 底部面板是真正的页签：**终端**（程序 IO）/ **日志**（IDE 与语言服务事件：LSP 启停、
  每次诊断的条数、运行耗时）/ **问题**（诊断树）/ **设计器**（窗口预览）。程序输出**只**进终端，
  不再往日志页抄一份
- **终端是真终端**（VSCode 那种：历史 + 输入在**同一个文本**里，最后一行是 `PS <目录>> ` + 光标）：
  回车执行命令 —— `cd <目录>`、`clear`、任意命令（`leno "main.leno"`、`dir` …），输出实时接在下面。
  历史区只读：点击/undo 想改历史会被弹回末尾。打开工程/文件会把终端目录切过去，`cd` 会改提示符。
- **程序运行中终端不显示 shell 提示符**（前台进程接管）：输入直接接在程序输出后面
  （`请输入一个数字12` 这样），回车喂给它的 stdin；程序退出后提示符才回来。
  结束语（`[完成] 代码 0`）不进终端，只在「输出」页和状态栏
- 命令行按 shell 风格着色：`PS …>` 提示符青、命令名棕黄、引号参数棕红、`-x`/`/x` 选项深蓝；
  程序输出不参与着色（`app_actions.term_highlight`，颜色在 `ui/theme.leno` 的 `TERM_*`）
- **编码**：中文 Windows 的命令输出是 GBK（`cmd` 报错、`ipconfig` 等），管道会按
  “不是合法 UTF-8 就按系统 ANSI 转成 UTF-8” 兜底（`src/module/sys/sys.c` 的 `_pipe_read`）——
  不会再把非法字节塞进字符串导致整段乱码/错位
- `视图 → 颜色色块`（**IDE 默认开启**，可随时关）：`#RRGGBB` / `#RRGGBBAA` 字面量加**彩色底**
  （不占位、不压后面的字），点字面量 → 弹出 SV + 色相拾色器，拖动即时写回代码

### 编辑器的键盘行为（2026-12-06）

- **缩进**：`Tab` 按制表位补 4 空格；有跨行选区时**整块**缩进；`Shift+Tab` 反缩进
- **自动缩进**：回车继承当前行缩进；行尾是 `{` `(` `[` 时新行再加一级
- **自动配对**：输入 `(` `[` `{` `"` `'` 自动补右半边，再输入闭合符直接跨过去，退格成对删
- **扩选**：`Shift` + 方向键 / `Home` / `End`（锚点固定，反向会缩回）；双击选词（继续拖动按词扩选）、
  三击选整行（含换行）；拖到编辑区外会**自动滚动**继续选
- **按词操作**：`Ctrl+←/→` 按词移动、`Ctrl+Backspace/Delete` 按词删除
- **行操作**：`Alt+↑/↓` 移动整块、`Shift+Alt+↑/↓` 复制整块、`Ctrl+/` 切换行注释、
  `Ctrl+[` / `Ctrl+]` 缩进·反缩进
- **括号**：光标贴着括号时高亮配对（可跨行），`Ctrl+Shift+\` 跳到配对位置；
  括号按嵌套深度着色（**最外层保持正文黑色**，嵌 1 级金、2 级紫、3 级蓝），
  光标所在括号对之间画一条竖直引导线
- **跨行块注释**：高亮带行状态（`set_state_highlighter`），`/* … */` 跨行时后面几行仍是注释色
- **查找 / 替换**：`Ctrl+F` 或 `Ctrl+H`（编辑 → 查找 / 替换…）打开浮层，输入即**实时高亮全部命中**
  并显示「共 N 处」；回车 / 下一个 / 上一个 / 替换 / 全部替换
- **跳转行**：`Ctrl+G`（编辑 → 跳转行…）；`F3` = 查找下一个
- 保存时**按原文件行尾写回**：CRLF 的文件不会被悄悄改成 LF，反之亦然
- `视图 → 自动换行 / 缩进参考线 / 当前行高亮` 都是运行时开关，立刻作用于已打开的标签；
  菜单项都带图标，`视图` 里的开关项会在左侧显示**对勾**（勾位整列预留，勾/不勾文字不跳）
- **代码折叠**（照 Monaco/VS Code 的 indentation folding）：行号与代码之间的 `∨/›` 折角点一下
  折叠/展开，折叠行末尾显示 `…`；`Ctrl+Shift+[` 折叠当前行、`Ctrl+Shift+]` 展开；
  编辑 → 全部折叠 / 全部展开。折叠只影响显示行表，因此滚动、光标上下移动、点击定位都会
  自动跳过被折掉的行

> 这些能力都实现在框架 `LenoSDL3/lib/sdl_edit.leno`（`set_search` / `find_next` / `find_prev` /
> `select_range` / `insert_text` / `set_decorations` …），IDE 只负责调；回归用例见
> `LenoSDL3/test/test_edit_enh.leno`（34 项断言）。
- 终端/输出页追加内容后自动滚到底（`Edit.scroll_to_bottom`，新增的框架能力）
- 点图片（png/jpg/gif/bmp/ico/webp）在标签里**预览**（小图按原始尺寸居中，不放大糊图）；
  其它二进制（exe/dll/zip/pdf/字体/音视频…）显示「二进制文件」说明页，不再把乱码塞进编辑器；
  这两类标签不能保存/运行
- **终端 PTY + ANSI**（2026-12-15）：交互式进程优先用 `_pty_open`（框架层 ConPTY，Windows 动态加载
  kernel32 API；无控制台环境/老系统返回 -1 自动降级到 `_spawn_pipe` 双向管道）。子进程看到真终端 ⇒
  ANSI 颜色 / 全屏 TUI 正常。终端写文本前用 `strip_ansi` 剥掉 CSI/OSC 控制序列（`\x1b[31m` 之类不再
  显示成乱码）；颜色本身暂不还原（Edit 的 HiSpan 不能隐藏字符，需专用终端控件，见 ROADMAP）。
  `_pty_open` 在 `src/module/sys/sys.c`，读写/存活/杀进程完全复用 `_pipe_*` / `_kill`，自测 `LenoSys/test/test_pty.leno`
- `Ctrl+N` / `Ctrl+O`：新建 / 打开工程（与菜单一致）
- `文件 → 清理缓存`：删掉工程下 `.lenocache` / `.lenocache_lsp`
- `文件 → 工程属性`：工程名 / 工程路径 / 运行环境

## 主题（2026-12-15）

- `视图 → 深色主题`（或命令面板搜「深色主题」）在浅色 / 深色之间切换，状态持久化到 settings.json
- `ui/theme.leno` 的颜色改为 `export var` + `set_dark()`；控件创建时已拷贝颜色 ⇒
  `ide.leno` 用**重建窗口循环**切换主题：先快照两组标签（含未保存文本/光标）、工程与终端历史，
  `run` 返回后销毁旧窗口，用新调色板重建并 `restore_after_theme` 原样恢复
  （主题切换不影响未保存修改）
- 深色图标用 `assets/icons/dark/`（浅色线稿变体，`th.icon_path` 按主题切换）；
  代码高亮在 `ui/highlight.leno` 内置 VSCode Dark+ 配色（`set_dark`）

## 代码高亮

词表和**配色**都在 `assets/syntax/leno.json`，改配置不用改代码（重启 IDE 生效）。
词表直接对齐 `D:\CLeno\vscode-leno` 的 tmLanguage（关键字 / 类型 / 内置函数 / 内置模块），
颜色默认按 VSCode Light+ 取值（深色主题切到内置 Dark+ 配色）：

- `extensions`：**哪些文件启用高亮**，目前只有 `[".leno"]`（`.md` / `.txt` 等纯文本）
- `keywords` / `constants` / `types` / `functions` / `modules`：各类着色词表
- `line_comment` / `string_quotes`：行注释前缀、字符串引号
- `colors`：`default` / `comment` / `string` / `number` / `keyword` / `constant` /
  `type` / `function` / `module`，值写 `"#RRGGBB"` 或 `"#RRGGBBAA"`，缺省项回落到代码里的默认值

## 依赖的框架能力（LenoSDL3）

本工程使用以下控件能力，均在 LenoLang 主仓 `build/leno_module/LenoSDL3/lib/`：

- `Edit.line_numbers`：行号沟槽（默认关，新能力）
- `Edit.set_highlighter(func(string,int):Array[HiSpan])`：按行语法着色（默认关，新能力）
- `Button.image_path / image_tint / select_bar_w`：图标按钮与选中指示条
- `TreeView.image`：树节点图标
- `TabControl.addPage / setPageLayout / on_change`：多标签页
- `TabControl.closable / on_close / removePage`：可关闭标签（点标签右侧 ×）
- `TabControl` 标签溢出横向滚动（滚动条在标签栏**顶边**，底边留给激活下划线；支持滚轮 / 切页自动滚入）
- `OverlayDialog`：新建工程、关于 LenoIDE 两个窗口内模态浮层（不建 OS 窗口）；
  「关于」里带 Leno 官网 / GitHub / Gitee 三个 `LinkButton`（点一下用系统浏览器打开，
  框架 `LinkButton` 给了 `url` 且没绑 `onClick` 时默认行为就是开浏览器 ✓）
- `视图 → 工程资源管理器 / 控件工具箱 / 属性面板`：切换对应面板显隐（左栏两个都隐藏后
  整列收起、编辑区自动占满）；`重置布局` 会把三处都恢复
- `TreeView.on_click`：每次点中节点都回调（`on_change` 只在选中项变化时触发，重开同一文件会没反应）
- **资源管理器右键菜单**（VSCode 风格，每项带图标）：框架 `TreeView(context_menu: true)`
  默认关闭，这里显式启用；弹之前按节点类型重建两套菜单：
  - 通用：在侧边打开（文件：自动开启左右分屏并在右侧编辑区打开，同 VSCode Open to the Side；
    目录：右侧面板列出目录内容）/ 在文件资源管理器中打开 / 在集成终端中打开 /
    剪切 / 复制 / 复制路径 / 复制相对路径 / 重命名… / 删除 / 属性
  - 文件夹额外有「粘贴」；`.leno` 文件额外有「运行 Leno 脚本」
  - 剪切 / 复制用应用内文件剪贴板（SDL 剪贴板只有文本），粘贴支持目录递归复制；
    删除有确认框，重命名用单行输入浮层（`app/input_box.leno`）
- **资源管理器标题右侧三个小按钮**：新建文件 / 新建文件夹 / 刷新；菜单里也有同名项，
  且在**树下方空白处右击**会弹「新建文件 / 新建文件夹 / 刷新 / 粘贴」。
  新建用输入浮层取名，建完自动刷新树（新建文件还会顺手打开）
- `TreeView` 节点 `badge`（行尾灰色小字）/ `tip`（节点级悬停提示，进 `hint` 字段）：
  **默认关闭**，不写就不画、不占宽、不弹提示（问题面板的「行 6, 列 13」与完整路径就是它）
- `EditDecoration` 新增 `kind: 3`（波浪线）与 `endLine`（跨行）；`endCol <= startCol` 或 `-1`
  表示"到行尾"——诊断不必自己量行宽就能整段标出来（回归 `test_edit_deco.leno`）
- `EditDecoration.hint`：鼠标停在该装饰上自动弹 tooltip（**默认关闭**：空串不弹），
  支持 `\n` 多行；`Edit.deco_at(mx,my)` 返回鼠标落在哪条装饰上（应用也可自己接点击）
- `TabControl.set_badge(idx, "45")` / `set_badge_color(bg, fg)`：页签右侧的计数徽标
  （**默认关闭**：不设就不画、也不占标签宽度，老页签观感零变化）
- `ImageView(upscale: false)`：小图按原始尺寸居中显示（图片预览用，不放大糊图）
- `Splitter.set_first_visible / set_second_visible`：单侧隐藏（另一侧占满、分割条不画不拖，ratio 保留）
- `TabControl(tab_fill: true)`：页签等分铺满面板宽度（右侧 属性/AI 助手）
- `TreeView.set_placeholder`：运行时改空态提示（控件树的空态 / 侧边预览都靠它）
- `Edit(color_swatches: true)`：颜色字面量彩色底 + 点击弹 SV/色相拾色器，拖动写回十六进制
  （默认关；`set_color_swatches(bool)` 可运行时开关）
- **列块 / 矩形选择**（2026-12-15，框架 `sdl_edit.leno`）：多行模式下 `Alt` + 左键拖动选一个矩形，
  逐行按同一列区间高亮；输入字符 / 退格 / Delete / Ctrl+C 对该矩形内每一行同时生效（退格在零宽列块下
  = 多光标退格，每行删光标左边一个字符）。编程式 API：`begin_block/update_block/finish_block/
  clear_block/is_block_selecting/get_block_text/block_input/block_delete`。
  为什么独立字段：原选区是全文单段绝对下标，表达不了"每行各自一段、列相同"，混用会让撤销/复制/渲染全错位；
  做成独立 overlay 后 `blockSel=false` 时老代码逐字节不变（回归 `test_edit_enh/deco/hi_state` 全过）。
- `TitleBar(title_align: "center")`：标题按**整个窗口**居中（有嵌入式菜单时不再偏右）
- `TitleBar` 无边框窗口自动补 **DWM 阴影**（Windows；和系统里其它窗口一样有黑色投影）
- Splitter 比例按当前尺寸夹取（修复被占位尺寸钳位的问题）

代码字体用 `msyh.ttc`（微软雅黑）：中英文同一字体、基线一致、ClearType 不虚。
Consolas + 雅黑 fallback 会让汉字下沉且发虚，Noto Sans SC VF 也发虚，都勿换回。
等宽中英字体（Sarasa Mono SC）网络下载太慢未内置；若以后要纯等宽，把字体放进
`assets/fonts/` 并改 `ui/theme.leno` 的 `CODE_FONT` 即可。

示例标签页直接读本工程真实文件（`ide.leno` / `app/app_ctx.leno` / `README.md`），
不是自造代码；语法着色词表按真实 Leno 语法（`func` / `var` / `eif` / `use` 等）。

## 下一步

- 新建工程向导（Windows / Linux 目标选项）
- 工程模型 v2：模块图 / 依赖检查
- 调试（DAP）接线；打包目标补 macOS（Windows x64 / Linux x64 已支持）
- 控件树 v2（属性编辑、内联控件、跨文件）；可视化设计器
- AI 面板接入
- 完整清单见 [docs/ROADMAP.md](docs/ROADMAP.md)
