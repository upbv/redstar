# Lenix SDDM Theme

Install:
  sudo cp -r lenix /usr/share/sddm/themes/
  # /etc/sddm.conf.d/lenix.conf
  [Theme]
  Current=lenix

Requires SDDM 0.21+ with Qt6 greeter (metadata.desktop sets QtVersion=6).

Test without logging out:
  sddm-greeter-qt6 --test-mode --theme /usr/share/sddm/themes/lenix
