# 发布到 PyPI（OIDC Trusted Publishing）

> **发布归 CSA**：本文件只提供备料与步骤，小诺不执行 commit / push / tag / PyPI 上传。

## 0. 包名事实（必读）

- PyPI 上的 `novaos` **已被他人占用**（0.1.0，2026-03-03，另一作者），不可发布。
- 本仓分发名为 **`nova-kiosk`**，GitHub 仓库名仍为 `NovaOS`，import 包名仍为 `novaos`。
- 命令入口为 `nova-kiosk`（避免与他包 CLI 撞名）；`python -m novaos` 亦可用。
- **0.1.0 已发布成功**。PyPI 页面只读发布时的 README 与图片，本地改动（徽标 / qrc / 暗色主题）须发 **0.1.1** 才会在 PyPI 生效。

## 1. PyPI 侧一次性绑定

1. 登录 PyPI，打开 [Publishing 设置页](https://pypi.org/manage/account/publishing/)。
2. 新增 **pending publisher**，严格区分大小写：
   - **PyPI Project Name**: `nova-kiosk`
   - **Owner**: `eagleye-china`
   - **Repository name**: `NovaOS`
   - **Workflow name**: `publish.yml`
   - **Environment name**: `pypi`
3. 保存。GitHub 仓库需存在 `pypi` environment（工作流已声明 `id-token: write` 与 `contents: read`）。

## 2. 发布前自检（CSA 执行或复核）

```bash
python -m ruff check src tests
python -m pytest tests -q
python -m build --no-isolation
python -m twine check dist/*
nova-kiosk --check
nova-kiosk --simulate --slots 500 --ticks 5
```

口径：静态门禁 + 子集；不把 `EXIT=1` 说成全绿，不强算全库 pytest。

改图中资源须先派生、再编译，禁止手改派生文件：

```bash
python resources/icons/make_icons.py
cd resources && pyside6-rcc resources_rc.qrc -o ../src/novaos/resources_rc.py
```

## 3. 发版

```bash
git tag v0.1.1
git push origin v0.1.1
```

或在 GitHub Actions 页面手动触发 `publish.yml`。工作流会构建、执行 `twine check`、再以 OIDC 免密发布。

## 4. 边界

- 发布动作及对外担责事项全部由 CSA 执行。
- 设备镜像签名、客户交付、合同签署不在本流水线内。
- 禁止在对外文案中出现越权 Qt 商业授权表述（见 `THIRD_PARTY_NOTICES.md`）。
