package com.example.news.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.PageResult;
import com.example.news.common.Result;
import com.example.news.dto.CategoryCreateRequest;
import com.example.news.dto.CategoryUpdateRequest;
import com.example.news.dto.CategoryVO;
import com.example.news.service.CategoryService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "分类管理", description = "新闻分类CRUD")
@RestController
@RequestMapping("/api/categories")
@RequiredArgsConstructor
public class CategoryController {

    private final CategoryService categoryService;

    @Operation(summary = "分类列表(分页)")
    @GetMapping
    @PreAuthorize("hasAuthority('category:page')")
    public Result<PageResult<CategoryVO>> list(
            @RequestParam(defaultValue = "1") long page,
            @RequestParam(defaultValue = "10") long pageSize) {
        Page<CategoryVO> result = categoryService.listCategories(page, pageSize);
        return Result.success(PageResult.of(result.getRecords(), result.getTotal(), page, pageSize));
    }

    @Operation(summary = "全部启用分类")
    @GetMapping("/all")
    public Result<List<CategoryVO>> all(@RequestParam(defaultValue = "true") boolean tree) {
        if (tree) {
            return Result.success(categoryService.getAllCategories());
        }
        return Result.success(categoryService.getAllCategoriesFlat());
    }

    @Operation(summary = "分类详情")
    @GetMapping("/{id}")
    @PreAuthorize("hasAuthority('category:page')")
    public Result<CategoryVO> getById(@PathVariable Long id) {
        return Result.success(categoryService.getCategoryById(id));
    }

    @Operation(summary = "创建分类")
    @PostMapping
    @PreAuthorize("hasAuthority('category:create')")
    public Result<CategoryVO> create(@Valid @RequestBody CategoryCreateRequest request) {
        return Result.success("创建成功", categoryService.createCategory(request));
    }

    @Operation(summary = "更新分类")
    @PutMapping("/{id}")
    @PreAuthorize("hasAuthority('category:update')")
    public Result<CategoryVO> update(@PathVariable Long id, @Valid @RequestBody CategoryUpdateRequest request) {
        return Result.success("更新成功", categoryService.updateCategory(id, request));
    }

    @Operation(summary = "删除分类")
    @DeleteMapping("/{id}")
    @PreAuthorize("hasAuthority('category:delete')")
    public Result<Void> delete(@PathVariable Long id) {
        categoryService.deleteCategory(id);
        return Result.message("删除成功");
    }
}
