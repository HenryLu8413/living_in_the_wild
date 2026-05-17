# Living in the Wild

一个用 Python + pygame-ce 实现的二维像素风荒野求生小游戏。你需要在荒岛上收集资源、猎取食物、合成石斧、建造小船，并在多个岛屿之间航行。

## Version

当前版本: `v0.1.0`

## Features

- 像素风 2D 荒野求生玩法
- 生命值、饥饿值与昼夜循环
- 资源采集与 60 秒重生
- 动物攻击、狩猎与掉落食物
- 石斧合成与耐久消耗
- 房屋安全区与缓慢回血
- 船坞、造船与多岛航海
- 世界地图登岛切换

## Gameplay Loop

1. 收集木头、石头、纤维、浆果等资源
2. 用 `3 wood + 2 stone` 合成 stone axe
3. 狩猎动物，维持饥饿值和生命值
4. 在主岛收集足够木头建造船只
5. 从船坞出海，前往其他岛屿探索

## Controls

- `WASD` / 方向键: 移动或驾驶小船
- `Space`: 交互、采集、攻击、出海、登岛
- `E`: 吃一个食物
- `F`: 合成 stone axe
- `Esc`: 退出游戏

## Quick Start

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

## Screenshot

可以在仓库里补充一张游戏截图，例如 `docs/screenshot.png`，然后在这里展示：

```md
![Gameplay](docs/screenshot.png)
```

## Project Structure

- `main.py`: 程序入口
- `requirements.txt`: 项目依赖
- `game/settings.py`: 配置常量与版本号
- `game/entities.py`: 玩家、动物、资源实体
- `game/world.py`: 岛屿生成与核心玩法逻辑
- `game/game.py`: 主循环、输入处理与渲染

## Release Notes

首个公开版本聚焦于基础生存闭环和多岛航海体验，详细变更见 `CHANGELOG.md`。

## Roadmap

- 增加更多可合成道具和建筑
- 增加 NPC 交易或任务系统
- 增加更多岛屿地形与独特生物
- 增加音效、背景音乐和截图资源

## License

许可证暂未添加。发布前建议明确选择一种开源许可证，例如 MIT 或 Apache-2.0。
