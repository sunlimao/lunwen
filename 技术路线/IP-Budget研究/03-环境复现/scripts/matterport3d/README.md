# Matterport3D Habitat 数据准备

## 文件说明

- `download_mp.py`：官方邮件提供的原始 Python 2 下载脚本，仅作授权来源归档。
- `download_mp_habitat_only.py`：本项目使用的安全下载脚本，只下载 `mp3d_habitat.zip`，不会进入 1.3TB 原始扫描数据下载。

## 重要结论

当前 R004–R006 需要 Habitat 版 MP3D 场景，因此目标是：

```text
http://kaldir.vc.cit.tum.de/matterport/v1/tasks/mp3d_habitat.zip
```

不要直接运行以下命令：

```bash
python download_mp.py -o DATA_DIR --task_data habitat
```

官方脚本下载完 Habitat task data 后仍会提示继续，并可能在默认 `--id ALL` 下进入 1.3TB 原始数据下载。它同时使用 Python 2 语法，不适合作为当前服务器上的直接执行入口。

## 当前状态（2026-08-03）

- 已取得 Matterport3D 官方下载授权。
- 云服务器目前关机，尚未扩容数据盘。
- 尚未下载任何 MP3D 数据，不产生服务器费用。
- 官方 Habitat 压缩包 `Content-Length` 为 `16085306031` 字节，约 `14.98 GiB`。
- 服务器响应包含 `Accept-Ranges: bytes`，支持断点续传。

## 磁盘决策

2026-08-03 对远端 ZIP 中央目录和服务器实际占用完成核算：

- 当前 50GB 数据盘实际可用约 19GB，`uninavid-workspace` 已占约 31GB。
- ZIP 压缩包为 14.98GiB，完整解压为 20.81GiB，共 90 个场景、452 个条目。
- 其中 `.ply` 语义点云占 14.20GiB；当前 Uni-NaVid R2R 配置仅启用 `RGB_SENSOR`，不需要 `.ply`。
- 90 个 `.glb` 场景合计约 5.89GiB，`.navmesh` 合计约 0.01GiB。
- Pip 缓存约 2.8GB、Conda 包缓存约 2.7GB，必要时可释放约 5.5GB，但当前无需为了 R004 立即清理。

**当前决定：暂不扩容。** 下载时把 14.98GiB ZIP 临时放到约 30GB 空闲的系统盘，只把 `.glb` 与 `.navmesh` 解压到数据盘，然后立即删除系统盘上的 ZIP。按该方案，数据盘预计仍保留约 13GB，足以运行 R004–R006。

后续若要保留完整语义点云、训练产生大量 checkpoint，或数据盘余量低于 10GB，再扩容 20–50GB。无需下载 1.3TB 原始 Matterport3D，也无需扩容到 1TB。

## 后续服务器命令（容量确认后执行）

脚本应上传到服务器数据盘中的项目工具目录，数据直接写入持久化数据盘，不写 30GB 系统盘：

```bash
python3 download_mp_habitat_only.py \
  --agree-to-tos \
  -o /root/gpufree-data/datasets/matterport3d/downloads
```

下载支持 `.part` 断点续传。下载完成后先检查 ZIP 目录和磁盘余量，再解压到最终 Habitat 数据目录。

## 许可边界

该脚本和数据仅用于已获批的非商业学术研究。不要把授权下载链接、脚本或数据提交到公开仓库，也不要转发给未获授权人员。
