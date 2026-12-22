# -*- coding: utf-8 -*-
"""薄殼：版面、CSS、導覽列都在根目錄 scripts/build_textbook.py，要改請改那裡。

用法：python3 build.py all            # 依 textbook.json 每一冊都輸出到 study/
      python3 build.py <冊 key> [輸出路徑]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / 'scripts'))
from build_textbook import main

main(HERE, sys.argv[1:])
