package com.blog.service.impl;

import com.blog.dto.UserDTO;
import com.blog.dto.request.LoginRequest;
import com.blog.dto.request.RegisterRequest;
import com.blog.dto.response.AuthResponse;
import com.blog.entity.Role;
import com.blog.entity.RoleName;
import com.blog.entity.User;
import com.blog.entity.FaceInfo;
import com.blog.repository.RoleRepository;
import com.blog.repository.UserRepository;
import com.blog.repository.FaceInfoRepository;
import com.blog.security.JwtTokenProvider;
import com.blog.service.UserService;
import com.blog.util.HtmlSanitizer;
import jakarta.persistence.EntityNotFoundException;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.HashSet;
import java.util.Set;

@Slf4j
@Service
@RequiredArgsConstructor
public class UserServiceImpl implements UserService {
    private final UserRepository userRepository;
    private final RoleRepository roleRepository;
    private final FaceInfoRepository faceInfoRepository;
    private final PasswordEncoder passwordEncoder;
    private final AuthenticationManager authenticationManager;
    private final JwtTokenProvider jwtTokenProvider;

    @Override
    @Transactional
    public AuthResponse register(RegisterRequest request) {
        if (userRepository.existsByUsername(request.getUsername())) {
            throw new RuntimeException("用户名已存在");
        }
        if (userRepository.existsByEmail(request.getEmail())) {
            throw new RuntimeException("邮箱已被注册");
        }

        User user = new User();
        user.setUsername(request.getUsername());
        user.setPassword(passwordEncoder.encode(request.getPassword()));
        user.setEmail(request.getEmail());
        user.setNickname(request.getNickname() != null ? HtmlSanitizer.sanitize(request.getNickname()) : HtmlSanitizer.sanitize(request.getUsername()));

        // 设置默认角色
        Set<Role> roles = new HashSet<>();
        Role userRole = roleRepository.findByName(RoleName.ROLE_USER)
                .orElseThrow(() -> new RuntimeException("默认角色不存在"));
        roles.add(userRole);
        user.setRoles(roles);

        user = userRepository.save(user);

        // 创建空的人脸信息记录
        if (request.isCreateFaceInfo()) {
            FaceInfo faceInfo = new FaceInfo();
            faceInfo.setUserId(user.getId());
            faceInfo.setFaceData(new byte[0]); // 空的人脸数据
            faceInfo.setFaceImage(""); // 空的图片URL
            faceInfoRepository.save(faceInfo);
            log.debug("为用户 {} 创建空的人脸信息记录", user.getUsername());
        }

        String token = jwtTokenProvider.generateToken(user);

        return new AuthResponse(token, UserDTO.fromUser(user));
    }

    @Override
    public AuthResponse login(LoginRequest request) {
        try {
            log.info("尝试登录用户: {}", request.getUsername());
            
            Authentication authentication = authenticationManager.authenticate(
                new UsernamePasswordAuthenticationToken(request.getUsername(), request.getPassword())
            );

            SecurityContextHolder.getContext().setAuthentication(authentication);
            
            // 从数据库重新获取用户信息
            User user = userRepository.findByUsername(request.getUsername())
                    .orElseThrow(() -> new RuntimeException("用户不存在"));
            
            String token = jwtTokenProvider.generateToken(user);

            log.info("用户 {} 登录成功", user.getUsername());
            return new AuthResponse(token, UserDTO.fromUser(user));
        } catch (BadCredentialsException e) {
            log.error("登录失败: 用户名或密码错误 - {}", request.getUsername());
            throw new RuntimeException("用户名或密码错误");
        } catch (Exception e) {
            log.error("登录过程中发生错误: {}", e.getMessage(), e);
            throw new RuntimeException("登录失败: " + e.getMessage());
        }
    }

    @Override
    public UserDTO getCurrentUser() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        log.info("当前认证信息: {}", authentication);
        String username = authentication.getName();
        log.info("当前用户名: {}", username);
        User user = userRepository.findByUsername(username)
                .orElseThrow(() -> new RuntimeException("用户不存在"));
        return UserDTO.fromUser(user);
    }

    @Override
    @Transactional
    public UserDTO updateUser(UserDTO userDTO) {
        User user = userRepository.findById(userDTO.getId())
                .orElseThrow(() -> new EntityNotFoundException("用户不存在"));

        if (userDTO.getNickname() != null) {
            user.setNickname(HtmlSanitizer.sanitize(userDTO.getNickname()));
        }

        user = userRepository.save(user);
        return UserDTO.fromUser(user);
    }

    @Override
    public UserDTO getUserById(Long id) {
        User user = userRepository.findById(id)
                .orElseThrow(() -> new EntityNotFoundException("用户不存在"));
        return UserDTO.fromUser(user);
    }

    @Override
    public UserDTO getUserByUsername(String username) {
        User user = userRepository.findByUsername(username)
                .orElseThrow(() -> new EntityNotFoundException("用户不存在"));
        return UserDTO.fromUser(user);
    }

    @Override
    @Transactional
    public void deleteUser(Long id) {
        if (!userRepository.existsById(id)) {
            throw new EntityNotFoundException("用户不存在");
        }
        userRepository.deleteById(id);
    }

    @Override
    public AuthResponse faceLogin(Long userId) {
        log.info("尝试使用人脸登录用户: {}", userId);
        User user = userRepository.findById(userId)
                .orElseThrow(() -> new EntityNotFoundException("用户不存在"));

        // 虽然是人脸登录，但为了利用Spring Security的机制，可以创建一个临时的Authentication对象
        // 或者，如果UserService是无状态的，可以直接生成token
        // 这里我们直接生成token，因为AuthenticationManager主要用于密码认证

        String token = jwtTokenProvider.generateToken(user);

        log.info("用户 {} 人脸登录成功", user.getUsername());
        return new AuthResponse(token, UserDTO.fromUser(user));
    }
} 