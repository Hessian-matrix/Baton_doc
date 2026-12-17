Viobot2 Lite多融无人机应用
============================================================

VIObot2 Lite 融合双目视觉定位与 RTK：双目相机和 IMU 跟踪飞机相对周围环境的运动，D20 提供地理位置参考，用于校正累积漂移。

.. important::

   本组合产品涉及飞行安全。使用前必须完整阅读相关文档，并在拆桨条件下完成接线检查、方向检查和地面验收。不得以关闭飞控安全检查代替故障排查。

按应用需求使用融合定位
----------------------------

- **局部导航**：定点悬停、相对位移控制需要本地位置、姿态和速度。通过 ``fusion_odom`` 将融合里程计接入飞控的外部视觉接口。
- **地理坐标导航**：按经纬度执行航点任务时，通过 ``lla_odom`` 将融合位置和对地速度接入支持 MAVLink GPS 的飞控。

推荐入口
----------------

- :doc:`快速开始 <quickstart>`：完成基础接线、Web 配置和首次飞控接入。
- :doc:`飞控配置 <flight-controller-setup>`：配置 MAVLink 串口、GPS 和定位来源。
- :doc:`使用前检查 <preflight-checks>`：确认定位输入、坐标方向和飞控状态。

.. toctree::
   :hidden:
   :maxdepth: 2

   features
   quickstart
   components-data-flow
   installation-wiring
   flight-controller-setup
   lite-web-setup
   preflight-checks
   diagnostics
