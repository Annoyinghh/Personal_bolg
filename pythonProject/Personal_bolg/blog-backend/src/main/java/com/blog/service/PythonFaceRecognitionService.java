package com.blog.service;

import java.util.Map;

public interface PythonFaceRecognitionService {
    /**
     * 注册人脸
     * @param userId 用户ID
     * @param imagePath 图片路径
     */
    void registerFace(Long userId, String imagePath);

    /**
     * 验证人脸
     * @param imagePath 图片路径
     * @return 匹配的用户ID
     */
    Map<String, Object> verifyFace(String imagePath);
} 