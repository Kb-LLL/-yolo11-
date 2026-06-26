"""检查数据集当前状态"""
from pathlib import Path

dataset_root = Path(r'f:\sjywl\data\IndianMedicinalPlant')
exts = {'.jpg', '.jpeg', '.png', '.bmp'}

print("当前数据集状态：")
print("=" * 60)

for split in ['train', 'val', 'test']:
    split_dir = dataset_root / split
    if split_dir.exists():
        total = 0
        class_count = 0
        for class_dir in sorted(split_dir.iterdir()):
            if class_dir.is_dir():
                count = len([f for f in class_dir.iterdir() if f.is_file() and f.suffix.lower() in exts])
                if count > 0:
                    class_count += 1
                    total += count
        print(f"{split}: {class_count} 个类别, {total} 张图片")
    else:
        print(f"{split}: 目录不存在")

print("\n" + "=" * 60)
