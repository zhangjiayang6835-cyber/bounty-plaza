# 兑换系统 Web 服务

## 启动

```bash
cd web
pip install -r requirements.txt
python app.py
```

浏览器打开 http://localhost:8080/docs 查看 Swagger UI。

## 接口

| 接口 | 说明 |
|------|------|
| `GET /balance/{username}` | 查询余额和折合现金 |
| `POST /redeem` | 提交兑换申请（待管理员审核批准，不会自动扣款） |
| `GET /redeem/{id}` | 查询兑换状态 |
| `GET /history/{username}` | 兑换历史 |
| `GET /ledger` | 排行榜 |
