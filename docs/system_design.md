# 系统设计说明

本系统采用分层设计：

1. API 层：接收第三方 JSON 请求，完成参数校验和统一响应。
2. Schema 层：基于 Pydantic 定义请求参数。
3. Core 层：封装密码算法核心逻辑。
4. Utils 层：提供编码、填充、错误和响应等公共能力。
5. Tests 层：提供本地函数测试和接口测试。

## 调用流程

```mermaid
sequenceDiagram
    participant Client as 第三方程序
    participant API as FastAPI接口
    participant Core as 算法模块
    Client->>API: 发送JSON请求
    API->>Core: 调用算法函数
    Core-->>API: 返回计算结果
    API-->>Client: 返回JSON结果与状态码
```
