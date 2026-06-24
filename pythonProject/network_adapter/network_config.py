"""
电信和移动网络适配配置程序
支持网络检测、配置切换、连接测试等功能
"""

import subprocess
import socket
import time
import json
import os
import re
from dataclasses import dataclass
from enum import Enum
from typing import Optional, List, Dict


class NetworkType(Enum):
    """网络类型枚举"""
    CHINA_TELECOM = "中国电信"
    CHINA_MOBILE = "中国移动"
    CHINA_UNICOM = "中国联通"
    UNKNOWN = "未知"


@dataclass
class NetworkConfig:
    """网络配置数据类"""
    name: str
    dns_primary: str
    dns_secondary: str
    apn: str
    proxy: Optional[str] = None
    port: Optional[int] = None


# 预设网络配置
NETWORK_CONFIGS: Dict[NetworkType, NetworkConfig] = {
    NetworkType.CHINA_TELECOM: NetworkConfig(
        name="中国电信",
        dns_primary="218.2.135.1",
        dns_secondary="218.4.4.4",
        apn="ctnet",
        proxy=None,
        port=None
    ),
    NetworkType.CHINA_MOBILE: NetworkConfig(
        name="中国移动",
        dns_primary="211.136.192.6",
        dns_secondary="211.136.112.50",
        apn="cmnet",
        proxy=None,
        port=None
    ),
    NetworkType.CHINA_UNICOM: NetworkConfig(
        name="中国联通",
        dns_primary="221.5.88.88",
        dns_secondary="221.7.136.68",
        apn="3gnet",
        proxy=None,
        port=None
    )
}


class NetworkAdapter:
    """网络适配器类"""
    
    def __init__(self):
        self.current_config: Optional[NetworkConfig] = None
        self.config_file = "network_settings.json"
    
    def detect_network_type(self) -> NetworkType:
        """检测当前网络类型"""
        try:
            # 通过DNS服务器判断网络类型
            result = subprocess.run(
                ["nslookup", "www.baidu.com"],
                capture_output=True,
                text=True,
                timeout=10
            )
            output = result.stdout
            
            # 检查DNS服务器地址判断运营商
            telecom_dns = ["218.2", "218.4", "202.96", "61.128"]
            mobile_dns = ["211.136", "211.137", "211.138", "211.139"]
            unicom_dns = ["221.5", "221.6", "221.7", "202.102"]
            
            for dns in telecom_dns:
                if dns in output:
                    return NetworkType.CHINA_TELECOM
            for dns in mobile_dns:
                if dns in output:
                    return NetworkType.CHINA_MOBILE
            for dns in unicom_dns:
                if dns in output:
                    return NetworkType.CHINA_UNICOM
                    
        except Exception as e:
            print(f"检测网络类型失败: {e}")
        
        return NetworkType.UNKNOWN
    
    def get_current_ip(self) -> Optional[str]:
        """获取当前IP地址"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return None
    
    def get_network_interfaces(self) -> List[str]:
        """获取所有网络接口"""
        interfaces = []
        try:
            result = subprocess.run(
                ["netsh", "interface", "show", "interface"],
                capture_output=True,
                text=True,
                encoding='gbk'
            )
            lines = result.stdout.strip().split('\n')
            for line in lines[3:]:  # 跳过表头
                parts = line.split()
                if len(parts) >= 4:
                    interfaces.append(parts[-1])
        except Exception as e:
            print(f"获取网络接口失败: {e}")
        return interfaces

    def set_dns(self, interface: str, primary_dns: str, secondary_dns: str) -> bool:
        """设置DNS服务器"""
        try:
            # 设置主DNS
            subprocess.run(
                ["netsh", "interface", "ip", "set", "dns", 
                 f"name={interface}", "static", primary_dns],
                capture_output=True,
                check=True
            )
            # 设置备用DNS
            subprocess.run(
                ["netsh", "interface", "ip", "add", "dns",
                 f"name={interface}", secondary_dns, "index=2"],
                capture_output=True,
                check=True
            )
            print(f"DNS设置成功: {primary_dns}, {secondary_dns}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"DNS设置失败: {e}")
            return False
    
    def set_auto_dns(self, interface: str) -> bool:
        """设置自动获取DNS"""
        try:
            subprocess.run(
                ["netsh", "interface", "ip", "set", "dns",
                 f"name={interface}", "dhcp"],
                capture_output=True,
                check=True
            )
            print("已设置为自动获取DNS")
            return True
        except subprocess.CalledProcessError as e:
            print(f"设置自动DNS失败: {e}")
            return False
    
    def apply_config(self, network_type: NetworkType, interface: str) -> bool:
        """应用网络配置"""
        if network_type not in NETWORK_CONFIGS:
            print(f"不支持的网络类型: {network_type}")
            return False
        
        config = NETWORK_CONFIGS[network_type]
        self.current_config = config
        
        print(f"正在应用 {config.name} 配置...")
        success = self.set_dns(interface, config.dns_primary, config.dns_secondary)
        
        if success:
            self.save_config(network_type, interface)
        
        return success
    
    def test_connection(self, hosts: List[str] = None) -> Dict[str, bool]:
        """测试网络连接"""
        if hosts is None:
            hosts = ["www.baidu.com", "www.qq.com", "www.163.com"]
        
        results = {}
        for host in hosts:
            try:
                result = subprocess.run(
                    ["ping", "-n", "2", "-w", "1000", host],
                    capture_output=True,
                    timeout=10
                )
                results[host] = result.returncode == 0
            except Exception:
                results[host] = False
        
        return results
    
    def measure_latency(self, host: str = "www.baidu.com") -> Optional[float]:
        """测量网络延迟"""
        try:
            result = subprocess.run(
                ["ping", "-n", "4", host],
                capture_output=True,
                text=True,
                encoding='gbk',
                timeout=20
            )
            # 解析平均延迟
            match = re.search(r'平均 = (\d+)ms', result.stdout)
            if match:
                return float(match.group(1))
            # 英文系统
            match = re.search(r'Average = (\d+)ms', result.stdout)
            if match:
                return float(match.group(1))
        except Exception as e:
            print(f"测量延迟失败: {e}")
        return None
    
    def save_config(self, network_type: NetworkType, interface: str):
        """保存配置到文件"""
        config_data = {
            "network_type": network_type.value,
            "interface": interface,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            print(f"配置已保存到 {self.config_file}")
        except Exception as e:
            print(f"保存配置失败: {e}")
    
    def load_config(self) -> Optional[Dict]:
        """加载保存的配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"加载配置失败: {e}")
        return None
    
    def get_network_info(self) -> Dict:
        """获取完整网络信息"""
        return {
            "ip": self.get_current_ip(),
            "network_type": self.detect_network_type().value,
            "interfaces": self.get_network_interfaces(),
            "current_config": self.current_config.name if self.current_config else None
        }


def main():
    """主函数 - 命令行交互"""
    adapter = NetworkAdapter()
    
    print("=" * 50)
    print("       电信/移动网络适配配置程序")
    print("=" * 50)
    
    while True:
        print("\n请选择操作:")
        print("1. 检测当前网络类型")
        print("2. 查看网络信息")
        print("3. 应用电信网络配置")
        print("4. 应用移动网络配置")
        print("5. 应用联通网络配置")
        print("6. 设置自动获取DNS")
        print("7. 测试网络连接")
        print("8. 测量网络延迟")
        print("9. 查看网络接口")
        print("0. 退出")
        
        choice = input("\n请输入选项: ").strip()
        
        if choice == "1":
            network_type = adapter.detect_network_type()
            print(f"\n当前网络类型: {network_type.value}")
            
        elif choice == "2":
            info = adapter.get_network_info()
            print(f"\n当前IP: {info['ip']}")
            print(f"网络类型: {info['network_type']}")
            print(f"当前配置: {info['current_config'] or '未配置'}")
            
        elif choice in ["3", "4", "5"]:
            interfaces = adapter.get_network_interfaces()
            if not interfaces:
                print("未找到网络接口")
                continue
            
            print("\n可用网络接口:")
            for i, iface in enumerate(interfaces, 1):
                print(f"  {i}. {iface}")
            
            try:
                idx = int(input("选择接口编号: ")) - 1
                interface = interfaces[idx]
            except (ValueError, IndexError):
                print("无效选择")
                continue
            
            network_map = {
                "3": NetworkType.CHINA_TELECOM,
                "4": NetworkType.CHINA_MOBILE,
                "5": NetworkType.CHINA_UNICOM
            }
            adapter.apply_config(network_map[choice], interface)
            
        elif choice == "6":
            interfaces = adapter.get_network_interfaces()
            if interfaces:
                print("\n可用网络接口:")
                for i, iface in enumerate(interfaces, 1):
                    print(f"  {i}. {iface}")
                try:
                    idx = int(input("选择接口编号: ")) - 1
                    adapter.set_auto_dns(interfaces[idx])
                except (ValueError, IndexError):
                    print("无效选择")
                    
        elif choice == "7":
            print("\n正在测试网络连接...")
            results = adapter.test_connection()
            for host, success in results.items():
                status = "✓ 成功" if success else "✗ 失败"
                print(f"  {host}: {status}")
                
        elif choice == "8":
            print("\n正在测量网络延迟...")
            latency = adapter.measure_latency()
            if latency:
                print(f"平均延迟: {latency}ms")
            else:
                print("测量失败")
                
        elif choice == "9":
            interfaces = adapter.get_network_interfaces()
            print("\n网络接口列表:")
            for iface in interfaces:
                print(f"  - {iface}")
                
        elif choice == "0":
            print("再见!")
            break
        else:
            print("无效选项，请重新选择")


if __name__ == "__main__":
    main()
