# Living in the Wild

一个用 Python + pygame-ce 实现的二维像素风荒野求生小游戏基础框架。

## 当前玩法

- 玩家独自生存在荒岛上
- 地图中心有一个玩家的房子，初始出生在房子里
- 有生命值和饥饿值
- 岛上会生成树木、花草、石头、动物
- 可以采集资源
- 可以攻击动物并获得食物
- 动物会主动靠近并攻击玩家
- 吃食物可以恢复饥饿值和生命值
- 有昼夜时间流逝的概念
- 待在房子里时，饥饿值不会下降，生命值会缓慢恢复

## 安装依赖

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

## 启动游戏

```bash
.venv\Scripts\activate
python main.py
```

## 操作说明

- `WASD` / 方向键: 移动
- `空格`: 采集资源 / 攻击附近动物
- `E`: 吃一个食物
- `F`: 消耗 `3` 木头和 `2` 石头合成石斧
- `ESC`: 退出

## 合成系统

- 当前支持一个基础配方: `3 wood + 2 stone -> 1 stone axe`
- 石斧会提升采集效率，并提高攻击动物时的伤害
- 石斧累计打败 `20` 只动物后会损坏

## 资源刷新

- 动物被打败后，会在 `60` 秒后重新生成一只
- 树木、石头、灌木、花朵被采完后，也会在 `60` 秒后重新出现

## 项目结构

- `main.py`: 程序入口
- `game/settings.py`: 配置常量
- `game/entities.py`: 玩家、动物、资源实体
- `game/world.py`: 岛屿生成与游戏逻辑
- `game/game.py`: 主游戏循环与渲染
