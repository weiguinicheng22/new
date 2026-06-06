package com.example.news.unit;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.BusinessException;
import com.example.news.dto.*;
import com.example.news.entity.Category;
import com.example.news.mapper.CategoryMapper;
import com.example.news.service.impl.CategoryServiceImpl;
import com.example.news.testutil.TestDataBuilder;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.*;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("CategoryService 单元测试")
class CategoryServiceImplTest {

    @Mock CategoryMapper categoryMapper;
    @InjectMocks CategoryServiceImpl categoryService;

    @Nested
    @DisplayName("listCategories")
    class ListCategoriesTests {

        @Test
        @DisplayName("正常分页查询")
        void shouldReturnPagedCategories() {
            var cat = TestDataBuilder.createCategory(1L, "Tech", 0L, 0, 1);
            var page = new Page<Category>(1, 10, 1);
            page.setRecords(List.of(cat));

            when(categoryMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class))).thenReturn(page);

            Page<CategoryVO> result = categoryService.listCategories(1, 10);

            assertThat(result.getRecords()).hasSize(1);
            assertThat(result.getRecords().get(0).getName()).isEqualTo("Tech");
        }
    }

    @Nested
    @DisplayName("getAllCategories - 树形结构")
    class GetAllCategoriesTests {

        @Test
        @DisplayName("构建分类树")
        void shouldBuildTree() {
            var parent = TestDataBuilder.createCategory(1L, "Parent", 0L, 0, 1);
            var child = TestDataBuilder.createCategory(2L, "Child", 1L, 1, 1);
            var child2 = TestDataBuilder.createCategory(3L, "Child2", 1L, 2, 1);

            when(categoryMapper.selectList(any(LambdaQueryWrapper.class)))
                    .thenReturn(List.of(parent, child, child2));

            List<CategoryVO> result = categoryService.getAllCategories();

            assertThat(result).hasSize(1);
            assertThat(result.get(0).getChildren()).hasSize(2);
        }

        @Test
        @DisplayName("空列表不报错")
        void shouldHandleEmptyList() {
            when(categoryMapper.selectList(any(LambdaQueryWrapper.class))).thenReturn(List.of());

            List<CategoryVO> result = categoryService.getAllCategories();

            assertThat(result).isEmpty();
        }
    }

    @Nested
    @DisplayName("createCategory")
    class CreateCategoryTests {

        @Test
        @DisplayName("正常创建分类")
        void shouldCreateCategory() {
            CategoryCreateRequest req = new CategoryCreateRequest();
            req.setName("New Cat");
            req.setDescription("Desc");
            req.setParentId(0L);
            req.setSortOrder(1);

            when(categoryMapper.insert(any(Category.class))).thenReturn(1);

            CategoryVO result = categoryService.createCategory(req);

            assertThat(result.getName()).isEqualTo("New Cat");
        }

        @Test
        @DisplayName("默认排序和状态")
        void shouldDefaultSortAndStatus() {
            CategoryCreateRequest req = new CategoryCreateRequest();
            req.setName("Default");
            req.setDescription("Desc");

            when(categoryMapper.insert(any(Category.class))).thenAnswer(inv -> {
                Category c = inv.getArgument(0);
                assertThat(c.getSortOrder()).isEqualTo(0);
                assertThat(c.getStatus()).isEqualTo(1);
                return 1;
            });

            categoryService.createCategory(req);
        }
    }

    @Nested
    @DisplayName("updateCategory")
    class UpdateCategoryTests {

        @Test
        @DisplayName("正常更新分类")
        void shouldUpdateCategory() {
            var cat = TestDataBuilder.createCategory(1L, "Old", 0L, 0, 1);
            CategoryUpdateRequest req = new CategoryUpdateRequest();
            req.setName("Updated");

            when(categoryMapper.selectById(1L)).thenReturn(cat);
            when(categoryMapper.updateById(any(Category.class))).thenReturn(1);

            CategoryVO result = categoryService.updateCategory(1L, req);

            assertThat(result.getName()).isEqualTo("Updated");
        }

        @Test
        @DisplayName("分类不存在抛出异常")
        void shouldThrowWhenNotFound() {
            when(categoryMapper.selectById(999L)).thenReturn(null);

            assertThatThrownBy(() -> categoryService.updateCategory(999L, new CategoryUpdateRequest()))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("分类不存在");
        }
    }

    @Nested
    @DisplayName("deleteCategory")
    class DeleteCategoryTests {

        @Test
        @DisplayName("正常删除无新闻的分类")
        void shouldDeleteEmptyCategory() {
            var cat = TestDataBuilder.createCategory(1L, "Empty", 0L, 0, 1);
            when(categoryMapper.selectById(1L)).thenReturn(cat);
            when(categoryMapper.countNewsByCategory(1L)).thenReturn(0L);
            when(categoryMapper.deleteById(1L)).thenReturn(1);

            assertThatCode(() -> categoryService.deleteCategory(1L)).doesNotThrowAnyException();
        }

        @Test
        @DisplayName("有新闻的分类不能删除")
        void shouldNotDeleteCategoryWithNews() {
            var cat = TestDataBuilder.createCategory(1L, "Tech", 0L, 0, 1);
            when(categoryMapper.selectById(1L)).thenReturn(cat);
            when(categoryMapper.countNewsByCategory(1L)).thenReturn(5L);

            assertThatThrownBy(() -> categoryService.deleteCategory(1L))
                    .isInstanceOf(BusinessException.class)
                    .hasMessageContaining("无法删除");
        }
    }
}
