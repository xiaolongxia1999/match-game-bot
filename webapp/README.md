# Web 可视化调试工具

## 目录结构

```
webapp/
  app.py           # Flask后端API
  frontend/        # React前端（见下）
```

## 后端启动

```bash
cd webapp
pip install flask
python app.py
```

## 前端开发与构建

```bash
cd webapp
npx create-react-app frontend
cd frontend
npm install antd
# 将下方src内容覆盖frontend/src/
# 构建
npm run build
```

构建后，Flask会自动托管`frontend/build`目录。

## 访问

浏览器打开：http://localhost:5000

## 功能
- 拖动滑块切换step
- 棋盘可视化item_type_arr，支持三层切换
- 查看每步详细observation 