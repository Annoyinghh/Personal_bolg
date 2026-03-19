package com.blog.service;

import com.blog.entity.User;
import org.springframework.web.multipart.MultipartFile;
import java.io.IOException;
import java.util.Map;

public interface FaceRecognitionService {
    User registerFace(Long userId, MultipartFile image) throws IOException;
    Map<String, Object> verifyFace(MultipartFile image) throws IOException;
    boolean hasFaceInfo(Long userId);
} 