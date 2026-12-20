# -*- coding: utf-8 -*-
# Упаковывает все текстуры внутрь .blend (чтобы файл открывался на другом ПК без внешних путей).
# Запуск: blender -b dom_stalinka.blend --python pack_blend.py
import bpy

try:
    bpy.ops.file.make_paths_relative()
except Exception as e:
    print("make_paths_relative: ", e)
try:
    bpy.ops.file.pack_all()
except Exception as e:
    print("pack_all: ", e)
bpy.ops.wm.save_mainfile()
imgs = [i for i in bpy.data.images if i.source == 'FILE']
packed = sum(1 for i in imgs if i.packed_file is not None)
print("PACK_DONE images=%d packed=%d" % (len(imgs), packed))
