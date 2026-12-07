# Fox Hollow

小狐狸的圣诞木屋桌宠，一个 4:3 的圣诞木屋窗口，包含雪窗，姜饼屋，发光蘑菇，树桩小窝，圣诞树，四只礼盒，笔记本，照相机和一只戴围巾的小狐狸。

## 打开方式

1. 安装 Node.js 18 以上版本
2. 双击 `start.bat`，首次启动自动安装 Electron
3. 按住窗口四边拖动，右键菜单包含置顶，自启，更新，记录，退出

## 场景与互动

- **窗外与昼夜**：按本地 24 小时切换天色，包含日月星光，云朵，大雁，分时段阵雪和流星，点击窗帘可开关，点击窗台水晶球可摇动飞雪
- **矮柜与餐具**：点击姜饼屋可开关暖灯，热可可杯与饼干盘可拖放并存档，点击饼干盘可取曲奇投喂或补满，热可可空杯点击由玻璃壶续满
- **树桩小窝与蘑菇**：点击蘑菇切换明暗，点击树洞围巾切换四种配色
- **圣诞树与礼盒**：点击圣诞树开关彩灯，树下四只礼盒可点开触发八种彩蛋
- **笔记本与照相机**：支持拖放到书架，窗台，矮柜，树桩顶，地毯或地板并存档，点击笔记本可翻开合上，点击照相机可拍照闪光并弹出小狐狸相片，小狐狸会自主翻本写字，自拍或看镜头摆姿势
- **小狐狸**：支持蹦跳移动，点戳抚摸，惯性拎起，单摆晃动与转圈眩晕，吃曲奇喝热可可，夜冷烤暖，每日作息睡眠与唤醒

## 开发与测试

- 静态素材由 `art/export.py` 导出至 `assets/`，运行时仅加载 `assets/` 图片
- 压力测试：`python tools/check.py`（通过时输出「都好」）
- 预览录屏：`python tools/preview.py 输出.gif '[{"title":"吃曲奇","hour":20,"sec":6,"js":"Nest.food.takeOne(); Nest.fox.takeCookie(66, 74);"}]'`

## 目录结构

- `main.js`，`preload.js`，`index.html`，`style.css`，`start.bat`：Electron 窗口与界面壳
- `src/` 狐狸模块：`sprite.js`（像素缩放与外描边），`fox.js`（体态，步态，拎起与跳跃），`acts.js`（日常节奏与点戳），`night.js`（作息与睡眠），`warm.js`（冷暖与烤暖），`eat.js`（吃曲奇与喝可可），`play.js`（拆礼盒，水晶球，换围巾与扑松针），`toys.js`（笔记本与照相机互动）
- `src/` 场景模块：`sky.js`，`room.js`，`light.js`，`scarf.js`，`ambient.js`，`prop.js`，`food.js`，`food_fx.js`，`book.js`，`camera.js`，`gifts.js`，`fx.js`，`hand.js`，`ui.js`，`log.js`，`util.js`，`assets.js`，`main.js`
- `assets/`：全部纯 PNG 贴图与应用图标
- `art/`：素材生成与动图导出脚本
- `tools/`：`check.py`，`preview.py`

## 说明

窗口与动作架构参考了 [cyber-nest](https://github.com/tweetyluckless/cyber-nest)（MIT 协议）。
