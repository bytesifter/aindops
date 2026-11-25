// 宿主 profile 数据表：装配面差异只以数据表达，加宿主 = 加一行记录（不引入接口层）
//
// 权威分工：本表是 **CLI 装配面 profile 的唯一权威**（hostDir / 子目录 / manifestFile 以本表为准）；
// 声明面根候选目录（dirs / marker）以 `norms/defaults/agents-defaults.yaml` 的 `hosts` 段为唯一权威，
// 读者为 `declaration_root.py` / `declaration_root.sh`。两处互指，[禁止] 复述对方字段。
//
// 字段口径（行为契约见 cli/README.md）：
// - `hostDir`        宿主装配面根目录（声明面 / manifest / 机器面都落在它下面）
// - `skillsSubdir`   技能副本目录（两宿主都扫描 `<hostDir>/skills/`）
// - `commandsSubdir` 命令面目录；`null` 表示该宿主无命令面（如 dsh 用技能名直接调用）
// - `manifestFile`   部署清单文件名（单份 manifest，位于声明面根）

export const SUPPORTED_TARGETS = ["opencode", "dsh"] as const;

export type TargetId = (typeof SUPPORTED_TARGETS)[number];

export interface HostProfile {
  id: TargetId;
  hostDir: string;
  skillsSubdir: string;
  commandsSubdir: string | null;
  machinesSubdir: string;
  manifestFile: string;
}

export const HOST_PROFILES: Record<TargetId, HostProfile> = {
  opencode: {
    id: "opencode",
    hostDir: ".opencode",
    skillsSubdir: "skills",
    commandsSubdir: "commands",
    machinesSubdir: "machines",
    manifestFile: ".andops-manifest.json",
  },
  dsh: {
    id: "dsh",
    hostDir: ".dsh",
    skillsSubdir: "skills",
    commandsSubdir: null,
    machinesSubdir: "machines",
    manifestFile: ".andops-manifest.json",
  },
};

export function isSupportedTarget(target: string): target is TargetId {
  return (SUPPORTED_TARGETS as readonly string[]).includes(target);
}

/** 取宿主 profile；未知目标抛错（文案被 CLI 与测试依赖） */
export function hostProfile(target: string): HostProfile {
  if (!isSupportedTarget(target)) {
    throw new Error(`目标 agent "${target}" 暂不支持，当前仅支持: ${SUPPORTED_TARGETS.join(", ")}`);
  }
  return HOST_PROFILES[target];
}

/** 该宿主是否存在命令面 */
export function hasCommandsFace(profile: HostProfile): boolean {
  return profile.commandsSubdir !== null;
}
