package com.blog.service.impl;

import com.blog.entity.User;
import com.blog.entity.FaceInfo;
import com.blog.repository.UserRepository;
import com.blog.repository.FaceInfoRepository;
import com.blog.service.FaceRecognitionService;
import com.blog.service.PythonFaceRecognitionService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.UUID;
import java.util.Map;

@Service
public class FaceRecognitionServiceImpl implements FaceRecognitionService {
    private static final Logger logger = LoggerFactory.getLogger(FaceRecognitionServiceImpl.class);
    
    private final UserRepository userRepository;
    private final FaceInfoRepository faceInfoRepository;
    private final PythonFaceRecognitionService pythonService;

    @Value("${face.image.upload-dir}")
    private String uploadDir;

    @Autowired
    public FaceRecognitionServiceImpl(UserRepository userRepository,
                                    FaceInfoRepository faceInfoRepository,
                                    PythonFaceRecognitionService pythonService) {
        this.userRepository = userRepository;
        this.faceInfoRepository = faceInfoRepository;
        this.pythonService = pythonService;
    }

    @Override
    public User registerFace(Long userId, MultipartFile image) throws IOException {
        logger.debug("开始注册人脸，用户ID: {}", userId);
        
        User user = userRepository.findById(userId)
            .orElseThrow(() -> new RuntimeException("用户不存在"));

        // 检查是否已存在人脸信息记录
        if (!faceInfoRepository.existsByUserId(userId)) {
            // 创建空的人脸信息记录
            FaceInfo faceInfo = new FaceInfo();
            faceInfo.setUserId(userId);
            faceInfo.setFaceData(new byte[0]); // 空的人脸数据
            faceInfo.setFaceImage(""); // 空的图片URL
            faceInfoRepository.save(faceInfo);
            logger.debug("创建空的人脸信息记录");
        }

        // 保存临时图片
        String fileName = UUID.randomUUID().toString() + getFileExtension(image.getOriginalFilename());
        Path uploadPath = Paths.get(uploadDir);
        if (!Files.exists(uploadPath)) {
            Files.createDirectories(uploadPath);
        }
        Path filePath = uploadPath.resolve(fileName);
        Files.copy(image.getInputStream(), filePath);
        
        logger.debug("图片已保存到: {}", filePath);

        try {
            // 调用Python服务进行人脸特征提取和存储
            pythonService.registerFace(userId, filePath.toString());
            logger.debug("人脸注册成功");
            return user;
        } catch (Exception e) {
            logger.error("人脸注册失败", e);
            throw new RuntimeException("人脸注册失败: " + e.getMessage());
        } finally {
            // 删除临时文件
            Files.deleteIfExists(filePath);
        }
    }

    @Override
    public Map<String, Object> verifyFace(MultipartFile image) throws IOException {
        logger.debug("开始人脸验证");
        
        // 保存临时图片
        String tempFileName = "temp_" + UUID.randomUUID().toString() + getFileExtension(image.getOriginalFilename());
        Path uploadPath = Paths.get(uploadDir);
        Path filePath = uploadPath.resolve(tempFileName);
        Files.copy(image.getInputStream(), filePath);

        try {
            // 调用Python服务进行人脸识别
            Map<String, Object> result = pythonService.verifyFace(filePath.toString());
            logger.debug("人脸验证成功，返回结果: {}", result);
            return result;
        } catch (Exception e) {
            logger.error("人脸验证失败", e);
            throw new RuntimeException("人脸验证失败: " + e.getMessage());
        } finally {
            // 删除临时文件
            Files.deleteIfExists(filePath);
        }
    }

    @Override
    public boolean hasFaceInfo(Long userId) {
        logger.debug("检查用户人脸信息，用户ID: {}", userId);
        FaceInfo faceInfo = faceInfoRepository.findByUserId(userId);
        boolean hasFaceInfo = faceInfo != null && faceInfo.getFaceData() != null && faceInfo.getFaceData().length > 0;
        logger.debug("用户人脸信息状态: {}", hasFaceInfo);
        return hasFaceInfo;
    }

    private String getFileExtension(String fileName) {
        if (fileName == null) return "";
        return fileName.substring(fileName.lastIndexOf("."));
    }
} 