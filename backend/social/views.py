from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework import viewsets, status, generics, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from .models import UserProfile, Post, Comment
from .serializers import (
    RegisterSerializer, UserProfileSerializer,
    PostSerializer, CommentSerializer, UserMiniSerializer
)


# ─── Auth ──────────────────────────────────────────────────────────────────────

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user_id': user.id,
            'username': user.username,
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if not user:
            return Response({'error': 'Invalid credentials.'}, status=status.HTTP_400_BAD_REQUEST)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user_id': user.id,
            'username': user.username,
        })


class LogoutView(APIView):
    def post(self, request):
        request.user.auth_token.delete()
        return Response({'message': 'Logged out.'})


class MeView(APIView):
    def get(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile, context={'request': request})
        return Response(serializer.data)


# ─── User Profiles ─────────────────────────────────────────────────────────────

class UserProfileViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = UserProfile.objects.select_related('user').all()
    serializer_class = UserProfileSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(user__username__icontains=search)
        return qs

    @action(detail=True, methods=['post'])
    def follow(self, request, pk=None):
        target_profile = self.get_object()
        my_profile = request.user.profile
        if target_profile == my_profile:
            return Response({'error': 'Cannot follow yourself.'}, status=400)
        if my_profile in target_profile.followers.all():
            target_profile.followers.remove(my_profile)
            return Response({'following': False, 'followers_count': target_profile.followers_count})
        else:
            target_profile.followers.add(my_profile)
            return Response({'following': True, 'followers_count': target_profile.followers_count})

    @action(detail=False, methods=['patch'], parser_classes=[MultiPartParser, FormParser, JSONParser])
    def update_profile(self, request):
        profile = request.user.profile
        bio = request.data.get('bio')
        avatar = request.FILES.get('avatar')
        first_name = request.data.get('first_name')
        last_name = request.data.get('last_name')

        if bio is not None:
            profile.bio = bio
        if avatar:
            profile.avatar = avatar
        profile.save()

        user = request.user
        if first_name is not None:
            user.first_name = first_name
        if last_name is not None:
            user.last_name = last_name
        user.save()

        serializer = UserProfileSerializer(profile, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def posts(self, request, pk=None):
        profile = self.get_object()
        posts = Post.objects.filter(author=profile.user)
        serializer = PostSerializer(posts, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def followers_list(self, request, pk=None):
        profile = self.get_object()
        serializer = UserProfileSerializer(
            profile.followers.all(), many=True, context={'request': request}
        )
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def following_list(self, request, pk=None):
        profile = self.get_object()
        serializer = UserProfileSerializer(
            profile.following.all(), many=True, context={'request': request}
        )
        return Response(serializer.data)


# ─── Posts ─────────────────────────────────────────────────────────────────────

class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        feed_type = self.request.query_params.get('feed', 'all')
        if feed_type == 'following':
            my_profile = self.request.user.profile
            following_profiles = my_profile.following.all()
            following_users = User.objects.filter(profile__in=following_profiles)
            return Post.objects.filter(
                author__in=list(following_users) + [self.request.user]
            ).select_related('author', 'author__profile').prefetch_related('likes', 'comments')
        return Post.objects.all().select_related('author', 'author__profile').prefetch_related('likes', 'comments')

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def update(self, request, *args, **kwargs):
        post = self.get_object()
        if post.author != request.user:
            return Response({'error': 'Not authorized.'}, status=403)
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        post = self.get_object()
        if post.author != request.user:
            return Response({'error': 'Not authorized.'}, status=403)
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        post = self.get_object()
        if request.user in post.likes.all():
            post.likes.remove(request.user)
            return Response({'liked': False, 'likes_count': post.likes_count})
        else:
            post.likes.add(request.user)
            return Response({'liked': True, 'likes_count': post.likes_count})


# ─── Comments ──────────────────────────────────────────────────────────────────

class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer

    def get_queryset(self):
        return Comment.objects.filter(
            post_id=self.kwargs['post_pk']
        ).select_related('author', 'author__profile')

    def perform_create(self, serializer):
        post = Post.objects.get(pk=self.kwargs['post_pk'])
        serializer.save(author=self.request.user, post=post)

    def destroy(self, request, *args, **kwargs):
        comment = self.get_object()
        if comment.author != request.user:
            return Response({'error': 'Not authorized.'}, status=403)
        return super().destroy(request, *args, **kwargs)
