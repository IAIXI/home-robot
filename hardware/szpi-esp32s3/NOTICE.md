# 来源与许可

`original/szpi-esp32s3.epro2` 是 **立创·实战派 ESP32-S3 开发板** 的开源工程，作者为立创开发板（oshwhub 用户 `li-chuang-kai-fa-ban`），2026-12-21 从立创开源平台导出，未做修改：

https://oshwhub.com/li-chuang-kai-fa-ban/li-chuang-shi-zhan-pai-esp32-s3-kai-fa-ban

原工程采用 **GPL-3.0** 许可。本目录中由它衍生出来的内容（`analysis/` 下的器件清单、网表、引脚表和改板方案，以及之后基于它修改的工程文件）同样按 GPL-3.0 发布。许可全文：https://www.gnu.org/licenses/gpl-3.0.html

`extracted/` 是从工程文件解压出来的中间数据，可以用下面的命令重新生成，不放进仓库：

```bash
python3 - <<'EOF'
import zipfile
z = zipfile.ZipFile('original/szpi-esp32s3.epro2')
for i in z.infolist():
    if i.filename.endswith('.epru'):
        open('extracted/board.epru', 'wb').write(z.read(i))
EOF
python3 scripts/analyze.py extracted/board.epru analysis
```
