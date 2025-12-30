# Logo Implementation Guide for PNG Images

This guide explains how to use your custom PNG logo in the OmniQuery application.

## 1. Logo Requirements

For the best results, your logo should:
- Be in PNG format with transparent background (if needed)
- Have a 3:1 or 4:1 width to height ratio (e.g., 200x50px or 200x60px)
- Keep file size under 200KB for optimal performance
- Look good on both light and dark backgrounds

## 2. Simple Logo Replacement

1. Rename your logo image to `logo.png`
2. Place it in the `/public` directory
3. That's it! The Logo component is now configured to use PNG files

## 3. Logo Sizing

The Logo component automatically handles different sizes:

- Small (sm): 100x30px - Used in mobile views
- Medium (md): 133x40px - Default size in most places
- Large (lg): 167x50px - Used in headers and prominent places

## 4. Multiple Theme Support (Optional)

For different logos in light/dark modes:

1. Create two versions of your logo:
   - `/public/logo-light.png` - For dark theme (light colored logo)
   - `/public/logo-dark.png` - For light theme (dark colored logo)

2. Modify the Logo component to choose the right version:
   ```tsx
   <Image
     src={isDarkTheme ? "/logo-light.png" : "/logo-dark.png"}
     width={dimensions[size].width}
     height={dimensions[size].height}
     alt="OmniQuery Logo"
     className={cn(sizeClasses[size])}
   />
   ```

## 5. Logo with Text

The default implementation shows "OmniQuery" text next to your logo. If you want to:

- **Keep the text**: Ensure your logo doesn't already include the text
- **Remove the text**: Use the Logo component with `withText={false}`
  ```tsx
  <Logo withText={false} />
  ```

## 6. Testing Your Logo

After placing your logo file in the `/public` directory:

1. Run the application: `npm run dev`
2. Visit http://localhost:3000
3. Check that your logo appears correctly in the header
4. Test responsive behavior by resizing your browser window 