package com.blog.dto;

import lombok.Data;

// import com.blog.entity.User; // 已清理
// import com.blog.entity.Role; // 已清理

@Data
public class UserDTO {
    private Long id;
    private String username;
    private String email;
    private String nickname;
    // 移除 avatar, bio 字段
    // private String avatar;
    // private String bio;
    private String role; // 保留 role 字段，表示角色名
    // private java.time.LocalDateTime createdAt; // 如果不需要注册时间请移除

    // 恢复并修改 fromUser 方法
    public static UserDTO fromUser(com.blog.entity.User user) {
        UserDTO dto = new UserDTO();
        dto.setId(user.getId());
        dto.setUsername(user.getUsername());
        dto.setEmail(user.getEmail());
        dto.setNickname(user.getNickname());
        // 根据实际角色获取逻辑设置 role 字段
        dto.setRole(user.getRoles().stream().findFirst().map(role -> role.getName().name()).orElse(null));
        // 如果需要注册时间
        // dto.setCreatedAt(user.getCreatedAt());
        return dto;
    }
} 