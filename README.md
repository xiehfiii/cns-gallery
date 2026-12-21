# cns gallery

在 Codex 对话中检索 [CNS Paper Figure Gallery](https://daydayup-xq.github.io/cns-paper-figure-gallery/) 的公开索引，查看可访问的参考图、配色和论文来源。需要修改科研图时，插件引导 Codex 结合用户自己的数据与绘图脚本重绘。

## 使用示例

> 用 $cns-gallery 检索小麦根际微生物组的 α 多样性图，先列出三张图的 DOI、图号和链接，再分析它们如何同时展示分组、单样本与配对关系。

## 安装

需要支持插件的 Codex、Git 和 Python 3.10 或更新版本。图片预览需要 Pillow。命令行检索优先使用 curl，未安装时改用 Python 标准库。

```sh
git clone https://github.com/xiehfiii/cns-gallery.git
cd cns-gallery
python -m pip install -r requirements.txt
codex plugin marketplace add .
codex plugin add cns-gallery@wheat-research
```

保留已注册的本地目录，方便后续更新。仓库已公开，无需 GitHub 账号即可下载源码。

显示名为 **cns gallery**。Codex 调用标识为 `$cns-gallery`。市场标识保留 `wheat-research`，兼容已有安装。

## 从命令行检索

在仓库根目录运行以下命令。

```sh
python -X utf8 plugins/cns-gallery/skills/cns-gallery/scripts/gallery.py microbiom wheat rhizosphere --out results --limit 12 --preview 3
```

- 第一个词为必选匹配词，后续词参与排序。可使用英文词根或短语。
- 可加 `--journal Nature`、`--section results`、`--flagship` 或 `--year 2025` 筛选。通过 `--ids` 查找指定索引号时请用 DOI 和图号复核。
- 输出目录包含 JSON 结果、索引缓存及可用的预览。加 `--refresh` 可重新拉取索引。请核对已获取条数和清单总数，数据缺失时仅在可用记录范围内解释检索结果。
- 命令行脚本负责查询和预览，实际绘图由 Codex 根据数据与用户要求执行。预览提取的颜色只供参考。

## 来源和数据边界

本项目为独立的 Codex 插件。上游网站由 [daydayup-xq](https://github.com/daydayup-xq) 维护，论文及图片权利归相应作者或出版方所有。仓库只提供检索工具和使用说明，不附带图库、出版商原图、论文全文或个人项目数据。

检索脚本在本地匹配关键词，通过 HTTPS 获取公开索引及可访问的参考图，不把本地手稿或实验数据上传到图库。引用时请核对原始文献、图号、使用许可和来源链接。请勿将文献中的数据点或结论移入自己的图。
