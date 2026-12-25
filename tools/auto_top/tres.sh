for v in ${1:-A B C}; do export FRENTE=$v; python3 malla.py ${2:-.011} && python3 foto.py ${3:-.3} tres,cara 2>&1 | grep "Error:\|line [0-9]"; done; python3 -c "
import cv2,numpy as np
cv2.imwrite('/tmp/z.jpg',np.vstack([np.hstack([cv2.resize(cv2.imread(k+v+'.png'),(720,405)) for k in('tres','cara')]) for v in 'ABC']))"
