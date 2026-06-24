function column_chart(data) {

    var salaru_line = echarts.init(document.getElementById('scolumn_line'));
    window.addEventListener('resize', function () {
        salaru_line.resize();
    });
    var XData = data['name_list_x']; // X轴的数据
    var YData = data['num_list_y'];  // Y轴的数据

    var dataMin = parseInt(Math.min.apply(null, YData) / 2);

    var option = {
        backgroundColor: "#fff",   //设置图表的背景颜色
        grid: {                    //设置图表的网格
            height: '200px',
            width: '320px',
            left: '50px'
        },
        xAxis: {                 //x坐标轴
            axisTick: {
                show: false   // 不显示x轴刻度
            },
            splitLine: {
                show: false    // 不显示分隔线
            },
            splitArea: {
                show: false    // 不显示分隔区域
            },
            data: XData,       // 类目数据
            axisLabel: {
                formatter: function (value) {
                    var ret = ""; // 拼接类目项
                    var maxLength = 1; // 每项显示文字个数
                    var valLength = value.length; // X轴类目项的文字个数
                    var rowN = Math.ceil(valLength / maxLength); // 类目项需要换行的行数
                    if (rowN > 1) // 如果类目项的文字个数大于1
                    {
                        for (var i = 0; i < rowN; i++) {
                            var temp = ""; // 存放每次截取的字符串
                            var start = i * maxLength; // 开始截取的位置
                            var end = start + maxLength; // 结束截取的位置
                            temp = value.substring(start, end) + "\n";
                            ret += temp; // 拼接最终得到的字符串
                        }
                        return ret;
                    } else {
                        return value;
                    }
                },
                interval: 0,
                fontSize: 11,
                fontWeight: 100,
                textStyle: {
                    color: '#555',

                }
            },
            axisLine: {
                show: {
                    color: '#4d4d4d'
                }
            }
        },
        yAxis: {
            name: '房源数量/套',      //y轴的名称
            nameLocation: 'center',     //坐标轴名称显示的位置
            nameGap: 35,                //坐标轴名称与轴线的距离

            axisTick: {
                show: false
            },
            splitLine: {
                show: false
            },
            splitArea: {
                show: false
            },
            min: dataMin,
            axisLabel: {
                textStyle: {
                    color: '#9faeb5',
                    fontSize: 12,
                }
            },
            axisLine: {
                lineStyle: {
                    color: '#4d4d4d'
                }
            }
        },
        tooltip: {        //提示框
            trigger: "item",    //触发类型
            textStyle: {        //文本样式
                fontSize: 12
            },
            formatter: "{b0}: {c0}套"    //内容格式   b0代表小区名称，c0代表小区房源数量
        },
        series: [{       //图表的相关内容
            type: "bar",      //柱形图
            itemStyle: {      //矩形条的样式
                normal: {
                    color: {
                        type: 'linear',
                        x: 0,
                        y: 0,
                        x2: 0,
                        y2: 1,
                        colorStops: [{
                            offset: 0,
                            color: '#00d386' // 0% 处的颜色
                        }, {
                            offset: 1,
                            color: '#0076fc' // 100% 处的颜色
                        }],
                        globalCoord: false // 缺省为 false
                    },
                    barBorderRadius: 15,
                }
            },
            data: YData,    //y轴的数据
            label: {
                show: true,
                position: 'top',
                fontSize: 10
            }
        }]
    };
    salaru_line.setOption(option, true);
}