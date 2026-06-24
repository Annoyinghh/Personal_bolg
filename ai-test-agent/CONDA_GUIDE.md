# AI Test Agent - Conda环境使用指南

## 环境配置

### 1. 创建Conda环境

双击运行 `setup_conda.bat`，脚本会自动：
- 创建名为 `ai-test-agent` 的conda环境
- 安装Python 3.11
- 安装所有项目依赖

```bash
# 或手动执行
conda env create -f environment.yml
```

### 2. 启动项目

双击运行 `start_conda.bat`，脚本会自动：
- 激活conda环境
- 启动后端服务器
- 打开前端页面

```bash
# 或手动执行
conda activate ai-test-agent
python backend/main.py
```

## 环境管理

### 查看已安装的包
```bash
conda activate ai-test-agent
conda list
```

### 更新环境
```bash
conda env update -f environment.yml --prune
```

### 删除环境
```bash
conda env remove -n ai-test-agent
```

### 导出环境
```bash
conda activate ai-test-agent
conda env export > environment_backup.yml
```

## 手动操作

如果需要手动操作：

```bash
# 激活环境
conda activate ai-test-agent

# 启动后端
cd E:\PycharmProjects\ai-test-agent
python backend/main.py

# 在浏览器打开
# E:\PycharmProjects\ai-test-agent\frontend\index.html
```

## 故障排除

### 问题1：conda命令不存在
- 确保已安装Anaconda或Miniconda
- 将conda添加到系统PATH

### 问题2：环境创建失败
- 检查网络连接
- 尝试使用国内镜像源：
```bash
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/free/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main/
```

### 问题3：端口8000被占用
- 修改 `backend/main.py` 中的端口号
- 或关闭占用8000端口的程序

## 开发建议

1. 使用conda环境隔离项目依赖
2. 定期更新依赖包
3. 提交代码前导出environment.yml
4. 团队成员使用相同的环境配置
