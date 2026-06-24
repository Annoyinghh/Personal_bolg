

# yolov7训练预测教程文档

# 【广告区】[一键生成Springboot3+Vue3前后端代码、数据库表、数据库文档、接口文档，写毕设如此便捷！_哔哩哔哩_bilibili](https://www.bilibili.com/video/BV1dC4y1C7h3/?t=4.394326&spm_id_from=333.1350.jump_edge)

# 如果你的代码水平不是太好，

# 想做出一个比较不错的Springboot+Vue前后端分离的毕业设计，

# 欢迎考察我的代码生成器项目；

# 降低开发难度，简化开发流程；

# 让您最短时间做出一个比较不错的毕业设计项目；

# 本人私信微信navicat15，欢迎加微信交流咨询。

<img src="https://pic.imgdb.cn/item/66c4b95dd9c307b7e90fbf1d.jpg" style="zoom:25%;" />







# 【声明区】如需远程调试yolo全系项目，

# 可以微信联系up主，

# 知识付费，本人靠这个吃饭，

# 望各位老爷们轻点喷。别杠，杠就是你对！

## 【内容区】一、前置准备

1.计算机中需要安装的软件环境：

（1）anaconda

（2）pycharm

（3）nvidia驱动

2.对conda和pip配置国内镜像：

(1) anaconda配置国内镜像指令：

```python
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/free/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main/
conda config --set show_channel_urls yes
```

(2) pip配置国内镜像指令：

```python
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

3.创建虚拟环境并且激活：

```python
conda create -n yolov7 python=3.8
conda activate yolov7
```

4.根据自己nvidia版本下载对应的pytorch框架：

```python
conda install pytorch==2.0.0 torchvision==0.15.0 torchaudio==2.0.0 pytorch-cuda=11.7 -c pytorch -c nvidia
```

5.访问github下载yolov7源代码以及使用预训练的权重：

```python
https://github.com/WongKinYiu/yolov7
```

6.准备好自己yolo格式的数据集

7.将源码解压，将数据集和权重文件复制到源码的根目录

8.使用pycharm打开项目，并且配置刚才创建好的虚拟环境

9.下载yolov7需要的依赖：

```python
pip install -r requirements.txt	
```

## 二、开始训练

1.创建自己的数据集yaml文件

```yaml
# COCO 2017 dataset http://cocodataset.org

# download command/URL (optional)
download: bash ./scripts/get_coco.sh

# train and val data as 1) directory: path/images/, 2) file: path/images.txt, or 3) list: [path1/images/, path2/images/]
train: C:\Users\18237\Desktop\学习项目\yolov7-main\yolov7-main\datasets\images\train  # 118287 images
val: C:\Users\18237\Desktop\学习项目\yolov7-main\yolov7-main\datasets\images\val # 5000 images
test: C:\Users\18237\Desktop\学习项目\yolov7-main\yolov7-main\datasets\images\test  # 20288 of 40670 images, submit to https://competitions.codalab.org/competitions/20794

# number of classes
nc: 1

# class names
names: [ 'Box']
```

2.修改yolov7.yaml：

```python
# parameters
nc: 1 # number of classes
depth_multiple: 1.0  # model depth multiple
width_multiple: 1.0  # layer channel multiple
```

3.配置trian.py中一些参数例如训练的权重、轮次、选择gpu、每次的次数等

```python
    parser.add_argument('--weights', type=str, default=r'C:\Users\18237\Desktop\study\yolov7-main\yolov7-main\yolov7.pt', help='initial weights path')
    parser.add_argument('--cfg', type=str, default=r'C:\Users\18237\Desktop\study\yolov7-main\yolov7-main\cfg\training\yolov7.yaml', help='model.yaml path')
    parser.add_argument('--data', type=str, default='data/data.yaml', help='data.yaml path')
    parser.add_argument('--hyp', type=str, default='data/hyp.scratch.p5.yaml', help='hyperparameters path')
    parser.add_argument('--epochs', type=int, default=10)
```

4.运行train.py文件，开始训练：

## 三、开始预测

1.找出最后一次训练的最好权重的绝对路径进行复制到detect.py的第一个参数中：

```python
    parser.add_argument('--weights', nargs='+', type=str, default=r'yolov7.pt', help='model.pt path(s)')
```

2.找出要预测的图片的绝对路径复制到detect.py的第二个参数中：

```python
    parser.add_argument('--source', type=str, default='inference/images', help='source') 
```

3.设置device的值

```python
    parser.add_argument('--device', default='', help='cuda device, i.e. 0 or 0,1,2,3 or cpu')
```

4.运行detect.py文件，目标结果在runs中

## 四、相关技术官网

```python
英伟达驱动官网：
https://www.nvidia.cn/
Anaconda官网：
https://www.anaconda.com/
Anaconda配置国内镜像源：
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/free/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main/
conda config --set show_channel_urls yes
Pip配置国内镜像源：
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
Yolov10源码地址：
https://github.com/THU-MIG/yolov10
Pycharm官网地址：
https://www.jetbrains.com/pycharm/download/?section=windows#section=windows
Pytorch官网地址：
https://pytorch.org/
```

