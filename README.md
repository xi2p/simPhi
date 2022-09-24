# simPhi
Phigros 自制铺的播放器，兼容PEC与RPE

## 最新版本 v 1.1.0
实现了基于socket的Python客户端与Java服务端的通讯。  
通过Java本身的计算速度优势来减少SimPhi花在运算上的时间，并减少了超出屏幕边界的note不显示的问题。  
v 1.1.0 以后的版本需要在配置了Java的环境下才可以运行。  
class文件的编译环境为JDK 17。注意Java的运行路径要包含在系统的环境变量中。  

## 运行程序
1. 没有标明版本号的文件夹为最新版本   
2. 打开任意一个版本的文件夹，其display.py即为程序入口。运行该文件即可。   
3. 指定要播放的铺面，请修改display.py内的代码

		data.load_beatmap("../downloaded_beatmap/你的铺面.zip")  

4. load_beatmap函数可以支持未解压的zip铺面和已解压的铺面文件夹  