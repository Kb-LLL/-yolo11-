import os

base = "f:/sjywl/data/IndianMedicinalPlant/train"
classes = sorted(os.listdir(base))
total = 0
for d in classes:
    dp = os.path.join(base, d)
    if os.path.isdir(dp):
        count = len([f for f in os.listdir(dp) if f.lower().endswith(('.jpg','.jpeg','.png','.bmp'))])
        print(f"{d}: {count}")
        total += count
print(f"\nTotal: {total}")
print(f"Classes: {len(classes)}")
