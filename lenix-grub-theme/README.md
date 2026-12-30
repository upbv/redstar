# Lenix GRUB Theme (fixed)

修复内容：
- 将 theme.txt 中的字体名改为 `grub-mkfont` 生成的 pf2 内部完整名（`DejaVu Sans Regular 12/16`、`DejaVu Sans Mono Regular 14`），避免 GRUB 因精确匹配失败回退到默认字体。
- 将 GRUB 不支持的十进制百分比 `left = 10.5%` 改为 `left = 10%+10`（GRUB 解析到 `.5%` 会报 `unrecognized number` 导致主题加载失败）。
- 附带生成的 DejaVu 字体文件：DejaVuSans-12.pf2、DejaVuSans-16.pf2、DejaVuSansMono-14.pf2。

安装：
```sh
sudo mkdir -p /boot/grub/themes
sudo cp -r lenix /boot/grub/themes/
# /etc/default/grub 中设置：
# GRUB_THEME="/boot/grub/themes/lenix/theme.txt"
sudo grub-mkconfig -o /boot/grub/grub.cfg
```
