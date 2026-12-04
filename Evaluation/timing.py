# CPU: 13th Gen Intel(R) Core(TM) i7-13620H, 2400 Mhz, 10 Core(s), 16 Logical Processor(s)
import sys
import time
import glob

sys.path.insert(0, "./Preprocessing") # gets bryan's preprocessing.py
from preprocessing import read_image, load_slots, prepare_reference, analyse_frame, default_params

DATA = "./Preprocessing/Dataset/Version 1/"

slots_data = load_slots(DATA + "slots.json")
p = default_params()
size = (slots_data["image_width"], slots_data["image_height"])
ref = prepare_reference(read_image(DATA + "cv_ready/reference_cv.jpg"), size, p)

times = []
for path in sorted(glob.glob(DATA + "cv_ready/[0-9]*.jpg")):
    img = read_image(path)
    t0 = time.perf_counter()
    analyse_frame(img, ref, slots_data, p)
    t1 = time.perf_counter()

    ms = (t1 - t0) * 1000
    times.append(ms)

print(f"Frame count: {len(times)}")
print(f"Average ms: {sum(times) / len(times):.2f}")
print(f"Slowest ms: {max(times):.2f}")