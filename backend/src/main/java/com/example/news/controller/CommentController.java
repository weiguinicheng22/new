package com.example.news.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.PageResult;
import com.example.news.common.Result;
import com.example.news.dto.CommentVO;
import com.example.news.security.LoginUserDetails;
import com.example.news.service.CommentService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@Tag(name = "评论管理", description = "评论创建、审核、删除")
@RestController
@RequestMapping("/api/comments")
@RequiredArgsConstructor
public class CommentController {

    private final CommentService commentService;

    @Operation(summary = "评论列表")
    @GetMapping
    @PreAuthorize("hasAuthority('comment:page')")
    public Result<PageResult<CommentVO>> list(
            @RequestParam(defaultValue = "1") long page,
            @RequestParam(defaultValue = "10") long pageSize,
            @RequestParam(required = false) Long newsId,
            @RequestParam(required = false) Integer status) {
        Page<CommentVO> result = commentService.listComments(page, pageSize, newsId, status);
        return Result.success(PageResult.of(result.getRecords(), result.getTotal(), page, pageSize));
    }

    @Operation(summary = "发表评论")
    @PostMapping
    @PreAuthorize("isAuthenticated()")
    public Result<CommentVO> create(@RequestBody Map<String, Object> body,
                                     @AuthenticationPrincipal LoginUserDetails user) {
        Long newsId = Long.valueOf(body.get("newsId").toString());
        String content = (String) body.get("content");
        Long parentId = body.containsKey("parentId") && body.get("parentId") != null
                ? Long.valueOf(body.get("parentId").toString()) : null;
        return Result.success("评论成功", commentService.createComment(newsId, user.getUserId(), content, parentId));
    }

    @Operation(summary = "审核通过")
    @PutMapping("/{id}/approve")
    @PreAuthorize("hasAuthority('comment:approve')")
    public Result<Void> approve(@PathVariable Long id) {
        commentService.approveComment(id);
        return Result.message("审核通过");
    }

    @Operation(summary = "删除评论")
    @DeleteMapping("/{id}")
    @PreAuthorize("hasAuthority('comment:delete')")
    public Result<Void> delete(@PathVariable Long id) {
        commentService.deleteComment(id);
        return Result.message("删除成功");
    }
}
