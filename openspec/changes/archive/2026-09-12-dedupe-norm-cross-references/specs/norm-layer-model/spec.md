## MODIFIED Requirements

### Requirement: 引用格式

规范文件之间的引用 SHALL 使用相对路径 `./AGENTS-x.md` 加章节锚 `§x.y` 的形式。引用 SHALL NOT 仅写「§章节名」而无可定位的编号锚点。引用 SHALL 单向：权威文件 SHALL NOT 反向指向其下层文件以补充自身核心规则。引用目标 SHALL 可达：SHALL NOT 指向引用方所属项目类型不加载的文件（死引用），且引用关系 SHALL NOT 形成循环（A 指向 B 且 B 指向 A）。

#### Scenario: 可定位引用

- **WHEN** 某规范文件引用另一规范文件的某章节
- **THEN** 引用形式 SHALL 为 `./AGENTS-x.md §x.y`

#### Scenario: 死引用被拒

- **WHEN** 横切层规范文件引用仅程序项目层加载的文件来补充自身核心规则
- **THEN** 该引用 SHALL 视为不可达（死引用），须删去或改为不依赖下层

#### Scenario: 循环引用被拒

- **WHEN** 文件 A 引用了文件 B，且文件 B 又反向引用文件 A 以说明同一主题
- **THEN** 该引用关系 SHALL 视为循环，须改为单向

## ADDED Requirements

### Requirement: 主题单一权威

同一主题的规则正文 SHALL 仅存在于唯一权威文件；其他规范文件 SHALL NOT 复述该规则正文，仅 SHALL 以指针引用权威源。权威文件之间 SHALL NOT 就同一主题给出强度不一的重复规则。

#### Scenario: 仅改权威源一处

- **WHEN** 需要修改某主题的规则
- **THEN** 仅修改其权威文件一处即可生效，其余文件无需改动且不会出现不一致

#### Scenario: 复述被识别

- **WHEN** 某非权威文件复述了权威文件的规则正文
- **THEN** 该复述 SHALL 视为不合规，须改为指向权威源的指针
