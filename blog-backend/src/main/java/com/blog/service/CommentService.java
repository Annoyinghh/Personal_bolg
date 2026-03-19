package com.blog.service;

import com.blog.dto.CommentDTO;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

public interface CommentService {
    Page<CommentDTO> getCommentsByArticle(Long articleId, Pageable pageable);
    CommentDTO createComment(Long articleId, CommentDTO commentDTO);
    void deleteComment(Long id);
} 