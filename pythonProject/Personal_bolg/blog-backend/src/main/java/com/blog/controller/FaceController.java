package com.blog.controller;

import com.blog.entity.User;
import com.blog.service.FaceRecognitionService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import java.util.Map;

@RestController
@RequestMapping("/api/face")
public class FaceController {
    private final FaceRecognitionService faceRecognitionService;

    @Autowired
    public FaceController(FaceRecognitionService faceRecognitionService) {
        this.faceRecognitionService = faceRecognitionService;
    }

    @PostMapping("/register")
    public ResponseEntity<?> registerFace(@RequestParam("image") MultipartFile image,
                                        @RequestParam("userId") Long userId) {
        try {
            User user = faceRecognitionService.registerFace(userId, image);
            return ResponseEntity.ok(user);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(e.getMessage());
        }
    }

    @PostMapping("/verify")
    public ResponseEntity<?> verifyFace(@RequestParam("image") MultipartFile image) {
        try {
            Map<String, Object> result = faceRecognitionService.verifyFace(image);
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("success", false, "message", e.getMessage()));
        }
    }

    @GetMapping("/info/{userId}")
    public ResponseEntity<?> getFaceInfo(@PathVariable Long userId) {
        try {
            boolean hasFaceInfo = faceRecognitionService.hasFaceInfo(userId);
            return ResponseEntity.ok(hasFaceInfo);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(e.getMessage());
        }
    }
} 