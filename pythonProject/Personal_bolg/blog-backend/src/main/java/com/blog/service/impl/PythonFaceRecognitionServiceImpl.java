package com.blog.service.impl;

import com.blog.service.PythonFaceRecognitionService;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.HttpMethod;
import org.springframework.core.ParameterizedTypeReference;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import java.util.Map;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.core.io.FileSystemResource;
import org.springframework.util.MultiValueMap;
import java.util.Base64;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.HashMap;
import java.io.IOException;

@Service
public class PythonFaceRecognitionServiceImpl implements PythonFaceRecognitionService {
    private static final Logger logger = LoggerFactory.getLogger(PythonFaceRecognitionServiceImpl.class);
    
    private final RestTemplate restTemplate;
    private final String pythonServiceUrl;

    public PythonFaceRecognitionServiceImpl(
            @Value("${python.service.url}") String pythonServiceUrl) {
        this.restTemplate = new RestTemplate();
        this.pythonServiceUrl = pythonServiceUrl;
    }

    @Override
    public void registerFace(Long userId, String imagePath) {
        try {
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);

            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            body.add("userId", userId.toString());
            
            FileSystemResource fileResource = new FileSystemResource(imagePath);
            body.add("image", fileResource);

            HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

            ResponseEntity<Map<String, Object>> response = restTemplate.exchange(
                pythonServiceUrl + "/register",
                HttpMethod.POST,
                requestEntity,
                new ParameterizedTypeReference<Map<String, Object>>() {}
            );

            if (!response.getStatusCode().is2xxSuccessful()) {
                Map<String, Object> responseBody = response.getBody();
                throw new RuntimeException("Python服务注册人脸失败: " + 
                    (responseBody != null ? responseBody.get("error") : "未知错误"));
            }
        } catch (Exception e) {
            logger.error("调用Python服务注册人脸失败", e);
            throw new RuntimeException("注册人脸失败: " + e.getMessage());
        }
    }

    @Override
    public Map<String, Object> verifyFace(String imagePath) {
        try {
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            byte[] imageBytes = null;
            try {
                imageBytes = Files.readAllBytes(Paths.get(imagePath));
            } catch (IOException e) {
                logger.error("读取图片文件失败: {}", imagePath, e);
                throw new RuntimeException("读取图片文件失败", e);
            }

            String base64Image = Base64.getEncoder().encodeToString(imageBytes);

            Map<String, String> body = new HashMap<>();
            body.put("image", "data:image/jpeg;base64," + base64Image);

            logger.debug("发送人脸验证请求到: {}/recognize", pythonServiceUrl);
            logger.debug("请求头: {}", headers);
            logger.debug("请求体 (base64图片数据): {}...", base64Image.substring(0, Math.min(base64Image.length(), 100)));

            HttpEntity<Map<String, String>> requestEntity = new HttpEntity<>(body, headers);

            ResponseEntity<Map<String, Object>> response = restTemplate.exchange(
                    pythonServiceUrl + "/recognize",
                    HttpMethod.POST,
                    requestEntity,
                    new ParameterizedTypeReference<Map<String, Object>>() {}
            );

            if (!response.getStatusCode().is2xxSuccessful()) {
                 logger.error("Python服务验证人脸失败，状态码: {}", response.getStatusCode());
                 logger.error("Python服务验证人脸失败，响应体: {}", response.getBody());
                throw new RuntimeException("Python服务验证人脸失败: " + response.getBody());
            }

            Map<String, Object> responseBody = response.getBody();
            if (responseBody == null) {
                 logger.error("Python服务返回空响应");
                throw new RuntimeException("Python服务返回空响应");
            }

             logger.debug("Python服务验证人脸成功，响应体: {}", responseBody);

            if (responseBody.containsKey("success") && (Boolean) responseBody.get("success")) {
                if (responseBody.containsKey("user_id") && responseBody.get("user_id") != null) {
                    logger.debug("人脸匹配成功，用户ID: {}", responseBody.get("user_id"));
                    return responseBody;
                } else {
                     logger.warn("Python服务返回成功但未包含用户ID，响应体: {}", responseBody);
                    Map<String, Object> failedResponse = new HashMap<>();
                    failedResponse.put("success", false);
                    failedResponse.put("code", "FACE_NOT_MATCHED");
                    failedResponse.put("error", "人脸未匹配");
                    return failedResponse;
                }
            } else {
                 logger.warn("Python服务返回失败，响应体: {}", responseBody);
                Map<String, Object> failedResponse = new HashMap<>();
                failedResponse.put("success", false);
                failedResponse.put("error", responseBody.get("error") != null ? (String) responseBody.get("error") : "人脸识别失败");
                 failedResponse.put("code", responseBody.get("code") != null ? (String) responseBody.get("code") : "UNKNOWN_ERROR");
                return failedResponse;
            }
        } catch (Exception e) {
            logger.error("调用Python服务验证人脸失败", e);
            throw new RuntimeException("验证人脸失败: " + e.getMessage());
        }
    }
} 