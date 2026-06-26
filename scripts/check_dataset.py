from pathlib import Path

p = Path(r'f:\sjywl\data\IndianMedicinalPlant')
exts = {'.jpg', '.jpeg', '.png', '.bmp'}

# 检查 Aloevera 类别
for d in ['train', 'val', 'test']:
    aloevera_dir = p / d / 'Aloevera'
    if aloevera_dir.exists():
        count = len([f for f in aloevera_dir.iterdir() if f.is_file() and f.suffix.lower() in exts])
        print(f"{d}/Aloevera: {count} 张图片")
    else:
        print(f"{d}/Aloevera: 目录不存在")

# 检查总数
total = 0
for d in ['train', 'val', 'test']:
    dir_path = p / d
    if dir_path.exists():
        count = len([f for f in dir_path.rglob('*') if f.is_file() and f.suffix.lower() in exts])
        print(f"{d}: 总计 {count} 张图片")
        total += count
print(f"全部总计: {total} 张图片")
