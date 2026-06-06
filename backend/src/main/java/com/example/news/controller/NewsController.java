package com.example.news.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.PageResult;
import com.example.news.common.Result;
import com.example.news.dto.*;
import com.example.news.security.LoginUserDetails;
import com.example.news.service.NewsService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@Tag(name = "新闻管理", description = "新闻CRUD、审核流")
@RestController
@RequestMapping("/api/news")
@RequiredArgsConstructor
public class NewsController {

    private final NewsService newsService;

    @Operation(summary = "新闻列表")
    @GetMapping
    @PreAuthorize("hasAuthority('news:page')")
    public Result<PageResult<NewsVO>> list(
            @RequestParam(defaultValue = "1") long page,
            @RequestParam(defaultValue = "10") long pageSize,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) String status,
            @RequestParam(required = false) Long categoryId) {
        Page<NewsVO> result = newsService.listNews(page, pageSize, keyword, status, categoryId);
        return Result.success(PageResult.of(result.getRecords(), result.getTotal(), page, pageSize));
    }

    @Operation(summary = "新闻详情")
    @GetMapping("/{id}")
    @PreAuthorize("hasAuthority('news:page')")
    public Result<NewsVO> getById(@PathVariable Long id) {
        return Result.success(newsService.getNewsById(id));
    }

    @Operation(summary = "创建新闻")
    @PostMapping
    @PreAuthorize("hasAuthority('news:create')")
    public Result<NewsVO> create(@Valid @RequestBody NewsCreateRequest request,
                                 @AuthenticationPrincipal LoginUserDetails user) {
        return Result.success("创建成功", newsService.createNews(request, user.getUserId()));
    }

    @Operation(summary = "更新新闻")
    @PutMapping("/{id}")
    @PreAuthorize("hasAuthority('news:update')")
    public Result<NewsVO> update(@PathVariable Long id, @Valid @RequestBody NewsUpdateRequest request) {
        return Result.success("更新成功", newsService.updateNews(id, request));
    }

    @Operation(summary = "删除新闻")
    @DeleteMapping("/{id}")
    @PreAuthorize("hasAuthority('news:delete')")
    public Result<Void> delete(@PathVariable Long id) {
        newsService.deleteNews(id);
        return Result.message("删除成功");
    }

    @Operation(summary = "提交审核")
    @PutMapping("/{id}/submit")
    @PreAuthorize("hasAuthority('news:update')")
    public Result<Void> submit(@PathVariable Long id) {
        newsService.submitNews(id);
        return Result.message("已提交审核");
    }

    @Operation(summary = "审核通过")
    @PutMapping("/{id}/approve")
    @PreAuthorize("hasAuthority('news:approve')")
    public Result<Void> approve(@PathVariable Long id, @RequestBody(required = false) NewsApproveRequest request) {
        newsService.approveNews(id);
        return Result.message("审核通过");
    }

    @Operation(summary = "驳回")
    @PutMapping("/{id}/reject")
    @PreAuthorize("hasAuthority('news:approve')")
    public Result<Void> reject(@PathVariable Long id, @RequestBody NewsApproveRequest request) {
        newsService.rejectNews(id, request != null ? request.getRejectReason() : null);
        return Result.message("已驳回");
    }

    @Operation(summary = "发布")
    @PutMapping("/{id}/publish")
    @PreAuthorize("hasAuthority('news:publish')")
    public Result<Void> publish(@PathVariable Long id) {
        newsService.publishNews(id);
        return Result.message("已发布");
    }

    @Operation(summary = "下架")
    @PutMapping("/{id}/unpublish")
    @PreAuthorize("hasAuthority('news:publish')")
    public Result<Void> unpublish(@PathVariable Long id) {
        newsService.unpublishNews(id);
        return Result.message("已下架");
    }
}
