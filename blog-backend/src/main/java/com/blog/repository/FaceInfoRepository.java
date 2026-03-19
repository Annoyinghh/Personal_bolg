package com.blog.repository;

import com.blog.entity.FaceInfo;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface FaceInfoRepository extends JpaRepository<FaceInfo, Long> {
    boolean existsByUserId(Long userId);
    FaceInfo findByUserId(Long userId);
} 