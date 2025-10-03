import numpy as np

vec_doc = np.load("vec_doc.npy")
print("Shape:", vec_doc.shape)      
print("Kiểu dữ liệu:", vec_doc.dtype)

print(vec_doc[0][:100])  
