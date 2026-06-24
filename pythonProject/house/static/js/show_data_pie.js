function pie_chart(data) {
    // 初始化一个 Echarts实例
    var myChart = echarts.init(document.getElementById('pie'));
    window.addEventListener('resize', function () {
        myChart.resize();
    });
    var option = {
        tooltip : {
            trigger: 'item',    //提示框的触发类型为鼠标指针置于数据项图形上方时触发
            //提示框的文字格式  a是数据项图形的名称，即'户型的占比'，b代表户型的名称，c代表户型的数量，d代表百分比
            formatter: "{a} <br/>{b} : {c} ({d}%)",
        },
        series:[{      //饼图的数据及样式
            name: '户型的占比',
            type: 'pie',
            radius: ['0%', '50%'],
            center: ['50%', '60%'],
            labelLine: {
                normal: {
                    show: true
                },
                // 选中后加重表现
                emphasis: {
                    show: true
                }
            },
            // 饼状图的内部名字
            label: {
                normal: {
                    show: true
                },
                emphasis: {
                    show: true
                }
            },
            //
            itemStyle: {
                emphasis: {
                    shadowBlur: 10,
                    shadowOffsetX: 0,
                    shadowColor: 'rgba(0, 0, 0, 0.5)'
                }
            },
            data: data,   //设置绘制饼图的数据
        }]
    };

    myChart.setOption(option); // 根据配置项生成图表
}