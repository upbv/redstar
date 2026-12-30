# Lenix GRUB Theme

## 修复说明

旧版主题把整张卡片、标题、副标题、菜单文字、红色选中条和企鹅全都烘焙（画死）在
`background.png` 里，`theme.txt` 只是在上面叠了一个纯色 `select_*.png`。结果：

- 菜单项是假的，GRUB 真实的菜单文字叠在背景假文字上，条目一变就错位；
- 选中框只是浮在背景上的色块，按上下键时背景里的红条不会动，还会和真实选中项重复。

现在改为真正的 GRUB 组件：

- `background.png`：移除烘焙的卡片和文字，只保留海报插画；
- `panel.png`：卡片背景（圆角双线边框），通过 `+ image` 绘制在菜单下层；
- `+ label`：标题 “Lenix ★” 和副标题，使用真实 pf2 字体渲染；
- `divider.png`、`mascot.png`：分割线 / 企鹅装饰；
- `+ boot_menu`：真实启动菜单，条目来自 `grub.cfg`；
- `select_*.png`：9-slice 圆角选中框（左右 20px、上下 8px 边距，圆角半径 7px），随上下键移动。
  卡片宽度 36%，菜单列宽 22%，可以完整显示 “Advanced options for Arch Linux” 这类较长条目；
  同时最多显示 4 行，超过 4 项时菜单自动滚动（未绘制滚动条）。

字体（`grub-mkfont` 生成的 pf2，内部完整名与 `theme.txt` 中一致）：

- `DejaVuSans-Bold-50.pf2` → `DejaVu Sans Bold 50`（标题）
- `DejaVuSans-Bold-24.pf2` → `DejaVu Sans Bold 24`（副标题）
- `DejaVuSans-23.pf2` → `DejaVu Sans Regular 23`（菜单项）
- `DejaVuSans-12.pf2` → `DejaVu Sans Regular 12`（倒计时进度条）
- `DejaVuSansMono-14.pf2` → `DejaVu Sans Mono Regular 14`（终端）

> `grub-mkconfig` 会自动 `loadfont` 主题目录下的所有 `*.pf2`，无需在 `theme.txt` 中额外声明。
> GRUB 的组件按 `theme.txt` **声明顺序的逆序**绘制，所以 `panel.png` 写在最后作为底层背景。

## 安装

```sh
sudo mkdir -p /boot/grub/themes
sudo rm -rf /boot/grub/themes/lenix
sudo cp -r lenix /boot/grub/themes/
# /etc/default/grub 中设置：
# GRUB_THEME="/boot/grub/themes/lenix/theme.txt"
sudo grub-mkconfig -o /boot/grub/grub.cfg
```
