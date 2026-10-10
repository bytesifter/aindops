# Spec Delta

## ADDED Requirements

### Requirement: 可选预热驱动

`and-admit` 在 master 集成验证（部署 master + 完整测试）部署目标环境前，项目部署入口暴露**基础镜像预热**抓手（如 `warm` 动词）时 SHALL 于构建前驱动该抓手，使构建基础镜像就绪；入口未暴露该抓手时 SHALL 跳过并记「不适用」，SHALL NOT 臆断预热方式。基础镜像预热归应用侧（本 skill 驱动入口），SHALL NOT 依赖机器域提供。

#### Scenario: 入口暴露预热抓手时驱动

- **WHEN** master 集成验证进入构建步骤，且项目部署入口暴露基础镜像预热抓手
- **THEN** skill SHALL 于构建前驱动该抓手，使基础镜像就绪后再构建

#### Scenario: 入口未暴露预热抓手

- **WHEN** 项目部署入口未暴露基础镜像预热抓手
- **THEN** skill SHALL 跳过预热并记「不适用」，SHALL NOT 臆断预热方式
