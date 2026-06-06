package com.example.news.controller;

import com.example.news.common.Result;
import com.example.news.entity.Media;
import com.example.news.mapper.MediaMapper;
import com.example.news.security.LoginUserDetails;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.*;

@Slf4j
@Tag(name = "文件上传", description = "图片上传")
@RestController
@RequestMapping("/api/upload")
@RequiredArgsConstructor
public class UploadController {

    private final MediaMapper mediaMapper;

    @Value("${app.upload-dir:uploads/}")
    private String uploadDir;

    private static final Set<String> ALLOWED_TYPES = Set.of(
            "image/jpeg", "image/png", "image/gif", "image/webp"
    );
    private static final Set<String> ALLOWED_EXTENSIONS = Set.of(
            ".jpg", ".jpeg", ".png", ".gif", ".webp"
    );

    @Operation(summary = "上传图片")
    @PostMapping("/image")
    public Result<Map<String, String>> uploadImage(@RequestParam("file") MultipartFile file,
                                                    @AuthenticationPrincipal LoginUserDetails user) {
        if (file.isEmpty()) {
            return Result.badRequest("文件为空");
        }
        if (file.getSize() > 10 * 1024 * 1024) {
            return Result.badRequest("文件大小不能超过10MB");
        }

        String contentType = file.getContentType();
        String originalName = file.getOriginalFilename();
        String extension = "";
        if (originalName != null && originalName.contains(".")) {
            extension = originalName.substring(originalName.lastIndexOf(".")).toLowerCase();
        }

        if (!ALLOWED_TYPES.contains(contentType) || !ALLOWED_EXTENSIONS.contains(extension)) {
            return Result.badRequest("不支持的文件类型，仅允许 jpg/png/gif/webp");
        }

        String dateDir = LocalDate.now().format(DateTimeFormatter.ofPattern("yyyy/MM/dd"));
        String uuid = UUID.randomUUID().toString().substring(0, 8);
        String newFileName = uuid + extension;
        String relativePath = dateDir + "/" + newFileName;

        try {
            Path targetDir = Paths.get(uploadDir, dateDir);
            Files.createDirectories(targetDir);
            Path targetPath = Paths.get(uploadDir, relativePath);
            Files.write(targetPath, file.getBytes());

            Media media = new Media();
            media.setFileName(originalName);
            media.setFilePath(relativePath);
            media.setFileSize(file.getSize());
            media.setFileType(contentType);
            media.setUploadUserId(user != null ? user.getUserId() : null);
            mediaMapper.insert(media);

            Map<String, String> result = new HashMap<>();
            result.put("url", "/upload/" + relativePath);
            result.put("id", media.getId().toString());
            result.put("name", originalName);
            return Result.success(result);
        } catch (IOException e) {
            log.error("文件上传失败", e);
            return Result.error("文件上传失败");
        }
    }
}
