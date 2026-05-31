# 原始数据放置说明

## UCMerced LandUse（当前默认）

下载：http://weegee.vision.ucmerced.edu/datasets/landuse.html

### 方式 A：导入命令（推荐）

```powershell
cd backend
python scripts/data_process/import_raw_dataset.py "D:\你的路径\UCMerced_LandUse.zip"
# 或解压后的文件夹路径
```

### 方式 B：手动复制

解压到：

```text
backend/data/raw/UCMerced_LandUse/Images/
├── agricultural/
├── airplane/
└── ...（21 类，每类约 100 张 .tif）
```

## 已有图像+掩膜对（真实分割标注）

```text
backend/data/raw/images/
backend/data/raw/masks/
```

文件名一一对应，掩膜为单通道 PNG。

## 跑通流程（无数据时可用 demo）

```powershell
python scripts/data_process/create_demo_raw.py
python scripts/data_process/run_pipeline.py
```
