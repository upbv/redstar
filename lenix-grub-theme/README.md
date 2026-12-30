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
- `select_*.png`：9-slice 圆角选中框，随上下键移动。最多显示 4 行，超过 4 项时自动滚动（未绘制滚动条）。

### 分辨率

主题按 **2560×1600** 像素坐标设计（这台机器 UEFI GOP 不支持 1920×1080，
`GRUB_GFXMODE=1920x1080,auto` 实际会落到原生 2560×1600，内核 framebuffer
也是 2560×1600）。GRUB 的字体大小、`item_height` 等不支持百分比，所以布局按该分辨率
定尺寸；如果以后换了分辨率，需要按比例重新生成字体和图片尺寸。

字体（`grub-mkfont` 生成的 pf2，内部完整名与 `theme.txt` 中一致）：

- `DejaVuSans-Bold-67.pf2` → `DejaVu Sans Bold 67`（标题）
- `DejaVuSans-Bold-32.pf2` → `DejaVu Sans Bold 32`（副标题）
- `DejaVuSans-30.pf2` → `DejaVu Sans Regular 30`（菜单项）
- `DejaVuSans-16.pf2` → `DejaVu Sans Regular 16`（倒计时进度条）
- `DejaVuSans-12.pf2`、`DejaVuSansMono-14.pf2`（备用 / 终端）

> `grub-mkconfig` 会自动 `loadfont` 主题目录下的所有 `*.pf2`，无需在 `theme.txt` 中额外声明。
> GRUB 的组件按 `theme.txt` **声明顺序的逆序**绘制，所以 `panel.png` 写在最后作为底层背景。

## 安装

```sh
sudo rm -rf /boot/grub/themes/lenix
sudo cp -r /home/puppy/Projects/github/redstar/lenix-grub-theme/lenix /boot/grub/themes/
# /etc/default/grub 中设置：
# GRUB_THEME="/boot/grub/themes/lenix/theme.txt"
sudo grub-mkconfig -o /boot/grub/grub.cfg
```

`grub-mkconfig` 输出中应出现 `Found theme: /boot/grub/themes/lenix/theme.txt`。
