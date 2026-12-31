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

## 分辨率适配

GRUB 主题**不能在运行时缩放字体**：字体名对应的 pf2 是固定像素大小，
`item_height`、`item_spacing`、选中框边距等也都是固定像素，所以同一份
`theme.txt` 只对一种分辨率好看（之前按 1920×1080 做，在 2560×1600 上就会挤成一团，
反过来也一样）。

因此这里提供 `build.py`，以 2560×1600 为母版，按目标分辨率等比重新生成字体、
卡片、选中框、分割线、企鹅和背景图，并写好 `theme.txt`：

```sh
cd /home/puppy/Projects/github/redstar/lenix-grub-theme
python3 build.py --resolution auto     # 读取 /etc/default/grub 中的 GRUB_GFXMODE
# 或手动指定：python3 build.py --resolution 1920x1080
```

- `--auto` 优先读取 `/etc/default/grub` 里 `GRUB_GFXMODE` 的第一个 `WxH`
  （本机是 `1920x1080`），因为这才是 GRUB 渲染主题时实际使用的模式。
  只有在读不到 `GRUB_GFXMODE` 时才回退到 `/sys/class/graphics/fb0/virtual_size`；
  注意启动进入桌面后 `fb0` 由显卡驱动重新设置（本机 nvidia 是 2560×1600），
  并不代表 GRUB 的分辨率（内核日志 `Console: switching to ... 240x67`
  对应 GRUB 交接的 1920×1080）。
- 如果显示的分辨率和预期不符，可在 GRUB 菜单按 `c` 输入 `videoinfo`，带 `*` 的
  当前模式就是实际分辨率，再用 `--resolution WxH` 生成。
- 仓库里的 `lenix/` 是已生成好的 1920×1080 版本，`perview.png` 是实际 GRUB
  在该分辨率下的渲染效果。
- 背景图会按目标分辨率重新排版：保持原始 16:9 画面完整且不变形（aspect-fit），
  分辨率比例不同时用同图模糊暗化填充留白，不再拉伸或裁切。
- `src/` 存放母版素材：清理过的 `background.png` 和原始高分辨率 `mascot.png`。
- 依赖：`python3` + `Pillow` + `grub-mkfont`（以及 DejaVu 字体）。

`grub-mkconfig` 会自动 `loadfont` 主题目录下的所有 `*.pf2`，无需在 `theme.txt`
中额外声明。GRUB 的组件按 `theme.txt` **声明顺序的逆序**绘制，所以 `panel.png`
写在最后作为底层背景。

## 安装

```sh
python3 build.py --resolution auto   # 按实际分辨率重新生成 lenix/
sudo rm -rf /boot/grub/themes/lenix
sudo cp -r /home/puppy/Projects/github/redstar/lenix-grub-theme/lenix /boot/grub/themes/
# /etc/default/grub 中设置：
# GRUB_THEME="/boot/grub/themes/lenix/theme.txt"
sudo grub-mkconfig -o /boot/grub/grub.cfg
```

`grub-mkconfig` 输出中应出现 `Found theme: /boot/grub/themes/lenix/theme.txt`。
